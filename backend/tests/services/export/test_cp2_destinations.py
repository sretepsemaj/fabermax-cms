"""CP2 only: synthetic DB -> snapshot -> disposable Astro builds -> offline audit.

Run with a fresh environment installed from backend/app/requirements.txt:
  python backend/tests/services/export/test_cp2_destinations.py
The runner excludes inherited configuration and installs frontend/package-lock.json
with npm ci in a disposable source copy. No publication or browser execution.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import create_autospec, patch
from urllib.parse import unquote, urljoin, urlsplit

REPO = Path(__file__).resolve().parents[4]


def run(command: list[str], cwd: Path) -> None:
    result = subprocess.run(command, cwd=cwd, text=True, capture_output=True, timeout=240, check=False)
    assert result.returncode == 0, result.stdout + result.stderr
    print(result.stdout.strip())


def fingerprint(root: Path) -> dict[str, str]:
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob('*') if p.is_file() and not any(
                part == 'node_modules' for part in p.relative_to(root).parts)}


class HTMLReferences(HTMLParser):
    def __init__(self, text: str):
        super().__init__()
        self.refs: list[tuple[str, str]] = []
        self.canonical: list[str] = []
        self.og: list[str] = []
        self.feed(text)

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.canonical.append(attrs['href'])
        if tag == 'meta' and attrs.get('property') == 'og:url':
            self.og.append(attrs['content'])
        for attr in ('href', 'src', 'poster'):
            if attrs.get(attr):
                self.refs.append((tag + ':' + attr, attrs[attr]))
        for attr in ('srcset', 'imagesrcset'):
            if attrs.get(attr):
                # Fixture has no data-URL srcsets; classify data URLs separately.
                value = attrs[attr]
                if value.startswith('data:'):
                    self.refs.append((attr, value))
                else:
                    self.refs.extend((attr, item.strip().split()[0]) for item in value.split(',') if item.strip())
        if attrs.get('style'):
            self.refs.extend(('inline-css', value) for value in css_refs(attrs['style']))


def css_refs(text: str) -> list[str]:
    return [match[1] for match in re.findall(r'url\(\s*([\"\']?)(.*?)\1\s*\)', text)] + re.findall(r'@import\s+[\"\']([^\"\']+)', text)


def audit(repo: Path, origin: str, base: str, *, require_asset_probe: bool = True) -> None:
    prefix = '' if base == '/' else base
    counts: Counter = Counter()
    external: set[str] = set()

    def resolve(value: str, owner_url: str, kind: str) -> None:
        if not value:
            return
        if value.startswith(('#', '?')):
            counts['same-document'] += 1
            return
        parsed = urlsplit(value)
        if value.startswith('//') or (parsed.scheme and (parsed.scheme not in {'http', 'https'} or f'{parsed.scheme}://{parsed.netloc}' != origin)):
            external.add(value)
            counts['external'] += 1
            return
        url = urlsplit(urljoin(owner_url, value))
        path = unquote(url.path)
        assert not prefix or path == prefix or path.startswith(prefix + '/'), (kind, owner_url, value, 'missing prefix')
        local = path[len(prefix):] if prefix else path
        # A CMS route may itself begin with the base (e.g. /about/about/nested).
        # Strip exactly one deployment prefix and resolve the remaining site path.
        target = repo / local.lstrip('/')
        assert target.is_file() or (target / 'index.html').is_file(), (kind, owner_url, value, target)
        counts[kind] += 1

    html_files = list(repo.rglob('*.html'))
    assert len(html_files) >= 6
    for file in html_files:
        relative = file.relative_to(repo).as_posix()
        route = '/' if relative in {'index.html', '404.html'} else '/' + relative.removesuffix('index.html')
        expected = origin + prefix + route
        text = file.read_text()
        for forbidden in ('localhost', '127.0.0.1', 'LocalBusiness', 'Austin', 'favicon', '-thumb.webp'):
            assert forbidden not in text, (file, forbidden)
        parsed = HTMLReferences(text)
        assert parsed.canonical == [expected], (file, parsed.canonical, expected)
        assert parsed.og == [expected], (file, parsed.og, expected)
        for kind, value in parsed.refs:
            resolve(value, expected, kind)
        for style in re.findall(r'<style[^>]*>(.*?)</style>', text, re.DOTALL):
            for value in css_refs(style):
                resolve(value, expected, 'inline-css')
        for script in re.findall(r'<script[^>]*>(.*?)</script>', text, re.DOTALL):
            for value in js_refs(script):
                resolve(value, expected, 'inline-js')
    for file in repo.rglob('*'):
        if file.suffix not in {'.css', '.js', '.mjs'}:
            continue
        owner = origin + prefix + '/' + file.relative_to(repo).as_posix()
        for value in css_refs(file.read_text()) if file.suffix == '.css' else js_refs(file.read_text()):
            resolve(value, owner, file.suffix + '-dependency')
    required_kinds = ('img:src', 'a:href', 'link:href')
    if require_asset_probe:
        required_kinds += ('script:src', 'srcset', '.css-dependency', '.js-dependency')
    # Minimal previews need not inject CP2's visible synthetic asset probe.
    # All discovered references are still resolved above in either mode.
    assert all(counts[kind] for kind in required_kinds), counts
    assert (repo / '.nojekyll').is_file()
    assert (repo / 'index.html').is_file()
    if prefix:
        assert not (repo / base.strip('/') / 'export-manifest.json').exists()
    assert not any((repo / name).exists() for name in ('src', 'backend', 'frontend', 'export-src', 'node_modules'))
    print(f'PASS offline audit {origin}{base}: {len(html_files)} HTML files; {dict(counts)}; {len(external)} distinct external references classified, not fetched')


def js_refs(text: str) -> list[str]:
    # Static imports, dynamic imports, Vite preload dependency arrays and new URL assets.
    refs = re.findall(r'(?:\bfrom\s*|\bimport\s*(?:\(\s*)?)[\"\']([^\"\']+)[\"\']', text)
    refs += re.findall(r'new URL\(\s*[\"\']([^\"\']+)[\"\']\s*,\s*import.meta.url', text)
    refs += re.findall(r'[\"\']((?:\.?\.?/|_astro/)[^\"\'\s]+\.(?:js|mjs|css|png|webp|svg|woff2?)(?:[?#][^\"\']*)?)[\"\']', text)
    return list(set(refs))


def checks(root: Path) -> None:
    from pydantic import ValidationError
    from sqlalchemy.orm import Session

    from app.schemas.export import ExportBuildSettings, ExportSettings
    from app.services.export import builder, manifest

    valid = [('https://EXAMPLE.test/', ' /portfolio//nested/ ', 'https://example.test', '/portfolio/nested'),
             ('http://example.test:8080', '', 'http://example.test:8080', '/'),
             ('https://Example.test:443/', '/art-show_2/', 'https://example.test', '/art-show_2')]
    for origin, base, expected_origin, expected_base in valid:
        value = ExportBuildSettings(public_site_url=origin, base_path=base)
        assert (value.public_site_url, value.base_path) == (expected_origin, expected_base)
    assert ExportBuildSettings(public_site_url='https://example.test').base_path == '/'
    invalid = [{}, {'public_site_url': None}] + [{'public_site_url': value} for value in (
        '', 'example.test', '//example.test', 'ftp://example.test', 'https://user:pass@example.test',
        'https://user@example.test', 'https://example.test/path', 'https://example.test/?x',
        'https://example.test/#x', 'https://example.test?', 'https://example.test#',
        'https://exa mple.test', 'https://example.test\\other', 'https://example.test:bad', 'https://[::1]junk', 'https://bad^host', 'https:///')]
    invalid += [{'public_site_url': 'https://example.test', 'base_path': value} for value in (
        'https://other.test/path', '//other.test/path', '../path', '/a/../b', '/a/./b',
        '/a\\b', '/a?q', '/a#f', '/%2e%2e/x', '/%252e%252e/x', '/a%5cb', '/a%3fb', '/bad%escape', 'x:y')]
    with patch.object(builder, 'build_export_snapshot_db', side_effect=AssertionError('snapshot accessed before validation')), \
         patch.object(builder, 'create_export_run', side_effect=AssertionError('run written before validation')):
        for value in invalid:
            try:
                builder.create_static_build_placeholder_db(create_autospec(Session, instance=True), settings=ExportSettings(**value))
            except ValidationError:
                pass
            else:
                raise AssertionError(value)
        assert not (root / 'data' / 'exports').exists()
    # Low-level entry point also validates before deleting/writing build directories.
    dist = root / 'sentinel-dist'
    dist.mkdir()
    (dist / 'sentinel').write_text('keep')
    try:
        builder.build_static_astro_export(snapshot_dir=root, public_dir=root / 'no-public', dist_dir=dist,
                                         workspace=root, public_site_url='', base_path='/')
    except ValidationError:
        pass
    else:
        raise AssertionError('missing origin accepted')
    assert (dist / 'sentinel').read_text() == 'keep' and not (root / 'no-public').exists()
    # Historical run records read back with old settings; strict new input must not reject them.
    from datetime import UTC, datetime

    from app.db import SessionLocal, init_db
    from app.models import ExportRunRecord
    from app.services.sites.context import active_site_id
    init_db()
    with SessionLocal() as history_db:
        site_id = active_site_id(history_db)
        history_db.add(ExportRunRecord(id='legacy', site_id=site_id, created_at=datetime(2025, 1, 1, tzinfo=UTC), status='complete', stage='old', settings_json={'base_path': '/old-project'}))
        history_db.add(ExportRunRecord(id='old-defaults', site_id=site_id, created_at=datetime(2024, 1, 1, tzinfo=UTC), status='created', stage='old'))
        history_db.commit()
        runs = manifest.list_export_runs(history_db)
    assert runs[0].settings.public_site_url is None and runs[0].settings.base_path == '/old-project'
    assert runs[1].settings.public_site_url is None
    # FastAPI uses the strict request schema, not the historical record schema.
    from fastapi import FastAPI

    from app.api.deps import require_admin
    from app.api.endpoints.admin import export as endpoint
    from app.db import get_db
    app = FastAPI()
    app.include_router(endpoint.router)
    app.dependency_overrides[require_admin] = lambda: None
    app.dependency_overrides[get_db] = lambda: None
    schema = app.openapi()
    body = schema['paths']['/build']['post']['requestBody']
    assert body['required'] and body['content']['application/json']['schema']['$ref'].endswith('/ExportBuildSettings')
    assert 'public_site_url' in schema['components']['schemas']['ExportBuildSettings']['required']
    async def request(value):
        messages = []
        async def receive():
            return {'type': 'http.request', 'body': json.dumps(value).encode(), 'more_body': False}
        async def send(message):
            messages.append(message)
        await app({'type': 'http', 'asgi': {'version': '3.0'}, 'http_version': '1.1',
                   'method': 'POST', 'scheme': 'http', 'path': '/build', 'raw_path': b'/build',
                   'query_string': b'', 'root_path': '', 'headers': [(b'content-type', b'application/json')],
                   'server': ('test', 80), 'client': ('test', 1)}, receive, send)
        return messages[0]['status'], json.loads(b''.join(m.get('body', b'') for m in messages[1:]))

    with patch.object(endpoint, 'create_static_build_placeholder_db', side_effect=AssertionError('invalid request started build')):
        for value in [None, *invalid]:
            status, response = asyncio.run(request(value))
            assert status == 422 and response['detail'], (value, status, response)
    print(f'PASS: {len(invalid)} invalid destinations rejected before writes and by HTTP API; normalization, required API schema, historical storage')


def fixtures(root: Path, frontend: Path) -> None:
    from PIL import Image

    from app.api.endpoints.admin.export import post_export_build
    from app.db import SessionLocal, init_db
    from app.models import CmsPage, FooterSettings, Media, SiteConfig
    from app.schemas.export import ExportBuildSettings
    from app.services.export import builder
    from app.services.sites.context import active_site_id

    builder.FRONTEND_ROOT = frontend
    init_db()
    original = '/media/images/library/webp/original.webp'
    explicit = '/media/images/library/thumbs/explicit.webp'
    for path in (original, explicit):
        file = root / 'data' / path.lstrip('/')
        file.parent.mkdir(parents=True, exist_ok=True)
        Image.new('RGB', (8, 8), 'blue').save(file, 'WEBP')
    def content(*sections):
        return {'schema': 'page.sections.v1', 'sections': list(sections)}
    with SessionLocal() as db:
        db.add(SiteConfig(site_id=active_site_id(db), identity_json={'site_name': 'Synthetic CP2', 'logo_path': original}, seo_defaults_json={}))
        db.add(FooterSettings(site_id=active_site_id(db), show_page_links=True, show_custom_links=True, show_social_links=True, content_json={
            'custom_links': [{'id': 'nested', 'label': 'Footer nested', 'href': '/about/nested?q=footer#part'},
                             {'id': 'external', 'label': 'External', 'href': '//example.net/resource'}],
            'social_links': [{'platform': 'other', 'label': 'Mail', 'href': 'mailto:synthetic@example.net'}]}))
        hero = {'id': 'hero', 'type': 'hero', 'layout': 'hero.image_right', 'content': {
            'headline': 'Synthetic home', 'image': {'path': original + '?v=1#image', 'alt': 'Synthetic original', 'link': {'href': '/about/nested?from=image#part'}},
            'primary_action': {'label': 'Nested CTA', 'href': '/about/nested?from=cta#part'},
            'secondary_action': {'label': 'Email', 'href': 'mailto:synthetic@example.net'}}}
        grid = {'id': 'grid', 'type': 'thumbnail_grid', 'layout': 'thumbnail_grid.grid', 'content': {'heading': 'Synthetic thumbnails', 'thumbnails': [
            {'image': {'path': original, 'thumb_path': explicit, 'alt': 'Explicit thumbnail'}, 'link': {'href': '/art/painting/blue'}},
            {'image': {'path': original, 'alt': 'Original fallback'}, 'link': {'href': '/about/nested#part'}}]}}
        for path, template, sections in [('/', 'home', content(hero)), ('/about/nested', 'content', content(grid)), ('/art', 'content', content())]:
            db.add(CmsPage(site_id=active_site_id(db), title='Synthetic ' + path, path=path, template=template, published=True, show_in_nav=True, content_json=sections))
        db.add(CmsPage(site_id=active_site_id(db), title='Not published', path='/draft', template='content', published=False, content_json=content()))
        db.add(Media(site_id=active_site_id(db), file_key='synthetic', media_type='image', media_role='media_image', status='published',
                     file_path=original, thumb_path=explicit, collection='art', category='painting', slug='blue', title='Synthetic blue'))
        db.commit()
        for origin, base in [('https://wendyfostercreative.com', '/'), ('https://example.github.io', '/portfolio'),
                             ('https://example.github.io', '/about')]:
            settings = ExportBuildSettings(public_site_url=origin + '/', base_path=base)
            response = post_export_build(settings, None, db)
            assert response.data is not None
            result = response.data.run
            assert result.status == 'repo_shaped', result.model_dump()
            assert result.settings == settings
            assert result.output_path is not None
            workspace = Path(result.output_path)
            for file in (workspace / 'snapshot/manifest.json', workspace / 'repo/export-manifest.json'):
                assert json.loads(file.read_text())['settings'] == settings.model_dump()
            snapshot = json.loads((workspace / 'snapshot/pages.json').read_text())
            assert {p['path'] for p in snapshot['items']} == {'/', '/about/nested', '/art'}
            repo = workspace / 'repo'
            for route in ('about/nested', 'art/painting', 'art/painting/blue'):
                assert (repo / route / 'index.html').is_file()
            prefix = '' if base == '/' else base
            home = (repo / 'index.html').read_text()
            nested = (repo / 'about/nested/index.html').read_text()
            assert f'href="{prefix}/about/nested?from=cta#part"' in home
            assert f'href="{prefix}/about/nested?q=footer#part"' in home
            assert f'href="{prefix}/about/nested?from=image#part"' in home
            assert f'href="{prefix}/about/nested#part"' in nested
            for tag in ('header', 'footer'):
                region = re.search(fr'<{tag}\b[^>]*>(.*?)</{tag}>', home, re.DOTALL)
                assert region and f'href="{prefix}/about/nested"' in region[1], (base, tag)
            assert f'src="{prefix}{original}?v=1#image"' in home
            for image in (explicit, original):
                assert f'src="{prefix}{image}"' in nested
                assert (repo / image.lstrip('/')).is_file()
            audit(repo, origin, base)


def add_asset_probe(frontend: Path) -> None:
    """Test-only component exercises bundled assets absent from the current public UI."""
    probe = frontend / 'src' / 'cp2-probe'
    probe.mkdir()
    (probe / 'probe.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="8" height="8"><path d="M0 0h8v8H0z"/></svg>')
    (probe / 'dependency.ts').write_text("import image from './probe.svg?url&no-inline'; export const probe = image;\n")
    (probe / 'AssetProbe.astro').write_text("""---
import image from './probe.svg?url&no-inline';
---
<link rel="preload" as="image" href={image} />
<img src={image} srcset={`${image} 1x, ${image} 2x`} alt="Synthetic asset probe" />
<div class="cp2-asset-probe"></div>
<style>.cp2-asset-probe { background-image: url('./probe.svg?no-inline'); }</style>
<script>
  document.addEventListener('cp2-probe', async () => {
    const { probe } = await import('./dependency');
    document.documentElement.dataset.cp2Probe = probe;
  });
</script>
""")
    layout = frontend / 'src/layouts/BaseLayout.astro'
    layout.write_text(layout.read_text().replace("import '../styles/global.css';", "import '../styles/global.css';\nimport AssetProbe from '../cp2-probe/AssetProbe.astro';").replace('<main id="main-content" tabindex="-1">', '<AssetProbe /><main id="main-content" tabindex="-1">'))


def main() -> None:
    before = fingerprint(REPO / 'frontend')
    with tempfile.TemporaryDirectory(prefix='cp2-validation-') as directory:
        root = Path(directory)
        path = os.environ.get('PATH', '/usr/local/bin:/usr/bin:/bin')
        os.environ.clear()
        os.environ.update(PATH=path, HOME=str(root / 'home'), LANG='C.UTF-8',
                          DATA_DIR=str(root / 'data'), DB_PATH=str(root / 'data/app.db'),
                          DATABASE_URL=f'sqlite:///{root}/data/app.db',
                          FABERMAX_DEPLOY_KEY_ROOT=str(root / 'keys'),
                          ASTRO_TELEMETRY_DISABLED='1', npm_config_cache=str(root / 'npm-cache'),
                          XDG_CACHE_HOME=str(root / 'cache'))
        Path(os.environ['HOME']).mkdir()
        sys.path.insert(0, str(REPO / 'backend'))
        checks(root)
        frontend = root / 'frontend'
        shutil.copytree(REPO / 'frontend', frontend, ignore=shutil.ignore_patterns('node_modules', '.astro', 'dist', '.env*'))
        run(['npm', 'ci', '--no-audit', '--no-fund'], frontend)
        run(['node', str(Path(__file__).with_name('cp2_frontend_checks.mjs')), str(frontend)], root)
        # Builds must use snapshot data, never fetch API or external site resources.
        guard = root / 'offline.mjs'
        guard.write_text("globalThis.fetch = async (url) => { throw new Error('Unexpected build fetch: ' + url); };\n")
        os.environ['NODE_OPTIONS'] = f'--import={guard}'
        add_asset_probe(frontend)
        fixtures(root, frontend)
    assert fingerprint(REPO / 'frontend') == before, 'working frontend mutated'
    print('PASS CP2: isolated synthetic builds, DB snapshots, root repository layout; working frontend unchanged. No browser, hosting, deployment or CP3 route-selection claims.')


if __name__ == '__main__':
    main()
