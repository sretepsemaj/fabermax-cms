"""CP4: proposed Writing payload -> staging API -> snapshots -> local static site.

From backend: python -B -m tests.services.export.test_cp4_writing
Optional: --preview-dir /tmp/cms-cp4-preview (must not already exist).
No pytest, live server, customer data, credentials or publishing operations.
Frontend packages are installed in a disposable copy; builds cannot fetch APIs.
"""
from __future__ import annotations

import argparse
import asyncio
import copy
import json
import os
import re
import shutil
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from unittest.mock import patch
from urllib.parse import urlsplit

from tests.services.export.test_cp2_destinations import (
    REPO,
    HTMLReferences,
    audit,
    fingerprint,
    run,
)

PAYLOAD_PATH = REPO / 'backend/tests/fixtures/content_proposals/cp4/writing.create.json'
MESSAGE = 'There’s more to come. Please check back for writing and updates.'


class TextContent(HTMLParser):
    def __init__(self, markup: str):
        super().__init__()
        self.parts: list[str] = []
        self.feed(markup)

    def handle_data(self, data: str) -> None:
        self.parts.append(data)

    @property
    def text(self) -> str:
        return ''.join(self.parts).strip()


class StagingApi:
    """In-process ASGI requests against the real page routers, never a live URL."""

    def __init__(self) -> None:
        from fastapi import FastAPI

        from app.api.deps import require_admin
        from app.api.endpoints.admin.cms_pages import router as admin_router
        from app.api.endpoints.public.cms_pages import router as public_router
        from app.api.errors import ApiException
        from app.api.exception_handlers import api_exception_handler

        self.app = FastAPI()
        self.app.add_exception_handler(ApiException, api_exception_handler)
        self.app.include_router(admin_router, prefix='/api/admin/v1/pages')
        self.app.include_router(public_router, prefix='/api/public/v1/pages')
        # Only this private test app bypasses login; the real routers/DB logic run.
        self.app.dependency_overrides[require_admin] = lambda: None

    def request(self, method: str, path: str, payload: Any = None, *, status: int = 200) -> dict[str, Any]:
        async def invoke():
            messages: list[dict[str, Any]] = []

            async def receive():
                return {'type': 'http.request', 'body': json.dumps(payload).encode(), 'more_body': False}

            async def send(message):
                messages.append(message)

            url = urlsplit(path)
            await self.app({
                'type': 'http', 'asgi': {'version': '3.0'}, 'http_version': '1.1',
                'method': method, 'scheme': 'http', 'path': url.path, 'raw_path': url.path.encode(),
                'query_string': url.query.encode(), 'root_path': '',
                'headers': [(b'content-type', b'application/json')],
                'server': ('test', 80), 'client': ('test', 1),
            }, receive, send)
            assert messages[0]['status'] == status, messages
            return json.loads(b''.join(message.get('body', b'') for message in messages[1:]))

        return asyncio.run(invoke())


def seed_staging(root: Path, api: StagingApi) -> None:
    from PIL import Image

    from app.db import SessionLocal, init_db
    from app.models import Media, SiteConfig
    from app.services.sites.context import active_site_id

    init_db()
    image_path = '/media/images/fixture/portrait.webp'
    image_file = root / 'data' / image_path.lstrip('/')
    image_file.parent.mkdir(parents=True)
    Image.new('RGB', (8, 12), 'blue').save(image_file, 'WEBP')
    with SessionLocal() as db:
        db.add(SiteConfig(site_id=active_site_id(db), identity_json={'site_name': 'Synthetic CP4 preview'}, seo_defaults_json={}))
        db.add(Media(site_id=active_site_id(db), file_key='portrait', media_type='image', media_role='content_image',
                     status='published', file_path=image_path, collection='content-section',
                     category='about', slug='portrait', title='Synthetic portrait'))
        db.commit()

    for title, path, template, layout, image, order in (
        ('Home', '/', 'home', 'hero.image_right', '', None),
        ('Art', '/art', 'media', '', '', 10),
        ('About', '/about', 'content', 'content_hero.centered', image_path, 20),
        ('Contact', '/contact', 'content', 'content_hero.centered', '', 30),
        ('Image layout fixture', '/image-layout', 'content', 'content_hero.image_right', image_path, None),
    ):
        content = {} if template == 'media' else {
            'schema': 'page.sections.v1', 'sections': [{
                'id': 'fixture_intro', 'type': 'hero' if template == 'home' else 'content_hero',
                'layout': layout, 'content': {
                    'headline': title, 'body': 'Synthetic fixture; not customer content.',
                    'image': {'path': image, 'alt': 'Synthetic portrait', 'shape': 'natural'},
                },
            }],
        }
        api.request('POST', '/api/admin/v1/pages', {
            'title': title, 'path': path, 'template': template, 'published': True,
            'show_in_nav': order is not None, 'nav_order': order, 'content': content,
        }, status=201)


def exercise_payload(api: StagingApi) -> tuple[int, dict[str, Any]]:
    from app.db import SessionLocal
    from app.services.export.snapshot import build_export_snapshot_db

    payload = json.loads(PAYLOAD_PATH.read_text())
    assert payload['title'] == payload['nav_label'] == payload['seo_title'] == 'Writing'
    assert payload['path'] == '/writing' and payload['template'] == 'content'
    assert payload['published'] is False and payload['show_in_nav'] is True
    sections = payload['content']['sections']
    assert payload['content']['schema'] == 'page.sections.v1' and len(sections) == 1
    assert sections[0]['type'] == 'content_hero' and sections[0]['layout'] == 'content_hero.centered'
    assert sections[0]['content']['headline'] == 'Writing'
    assert sections[0]['content']['body'] == MESSAGE
    assert sections[0]['content']['image']['path'] == ''
    with SessionLocal() as db:
        baseline = build_export_snapshot_db(db)

    response = api.request('POST', '/api/admin/v1/pages', payload, status=201)
    assert response['ok'] and response['error'] is None
    assert (response['meta']['resource'], response['meta']['action']) == ('admin.pages', 'create')
    page = response['data']['page']
    for key, value in payload.items():
        assert page[key] == value, key
    page_id = page['id']
    assert api.request('GET', f'/api/admin/v1/pages/{page_id}')['data']['page'] == page
    duplicate = api.request('POST', '/api/admin/v1/pages', payload, status=400)
    assert duplicate['detail'] == 'Path already exists'
    missing = api.request('GET', '/api/public/v1/pages/by-path?path=/writing', status=404)
    assert missing['error']['code'] == 'PUBLIC_PAGE_NOT_FOUND'
    assert '/writing' not in {p['path'] for p in api.request('GET', '/api/public/v1/pages')['data']['items']}
    with SessionLocal() as db:
        assert build_export_snapshot_db(db) == baseline

    # The existing update API remains the editing mechanism; no JSON sync service.
    edited = copy.deepcopy(payload['content'])
    edited['sections'][0]['content']['body'] = 'Synthetic editing check.'
    assert api.request('PATCH', f'/api/admin/v1/pages/{page_id}', {'content': edited})['data']['page']['content'] == edited
    api.request('PATCH', f'/api/admin/v1/pages/{page_id}', {'content': payload['content'], 'published': True})
    published = api.request('GET', '/api/public/v1/pages/by-path?path=/writing')['data']['page']
    assert published['content'] == payload['content'] and published['published'] is True
    assert '/writing' in {p['path'] for p in api.request('GET', '/api/public/v1/pages')['data']['items']}
    print('PASS CP4 API: draft creation/readback, duplicate rejection, public/snapshot exclusion, editing and staging-only publication')
    return page_id, baseline


def check_rendered(repo: Path, base: str) -> None:
    prefix = '' if base == '/' else base
    expected = {'index.html', '404.html'} | {f'{path}/index.html' for path in ('art', 'about', 'contact', 'image-layout', 'writing')}
    assert {file.relative_to(repo).as_posix() for file in repo.rglob('*.html')} == expected
    writing = (repo / 'writing/index.html').read_text()
    headings = re.findall(r'<h1\b[^>]*>(.*?)</h1>', writing, re.DOTALL)
    assert [TextContent(heading).text for heading in headings] == ['Writing']
    paragraphs = re.findall(r'<p\b[^>]*>(.*?)</p>', writing, re.DOTALL)
    assert [TextContent(paragraph).text for paragraph in paragraphs].count(MESSAGE) == 1
    assert '<title>Writing</title>' in writing
    sections = re.findall(r'<section\b[^>]*>(.*?)</section>', writing, re.DOTALL)
    assert len(sections) == 1
    hero = sections[0]
    assert 'md:grid-cols-2' not in hero and 'md:order-2' not in hero
    assert 'justify-items-center' in hero and 'data-align="center"' in hero
    assert not any(kind == 'img:src' for kind, _ in HTMLReferences(hero).refs)
    assert 'Page heading' not in writing

    # Both desktop and mobile navigation use the CMS page records, on every page.
    for file in repo.rglob('*.html'):
        header = re.search(r'<header\b[^>]*>(.*?)</header>', file.read_text(), re.DOTALL)
        assert header is not None
        navs = re.findall(r'<nav\b[^>]*>(.*?)</nav>', header[1], re.DOTALL)
        assert len(navs) == 2
        for nav in navs:
            hrefs = [value for kind, value in HTMLReferences(nav).refs if kind == 'a:href']
            assert hrefs == [prefix + path for path in ('/art', '/about', '/contact', '/writing')], (file, hrefs)

    # Preserve the existing image-bearing layouts, including the About portrait.
    for route, reordered in (('about', True), ('image-layout', False)):
        markup = (repo / route / 'index.html').read_text()
        section = re.search(r'<section\b[^>]*>(.*?)</section>', markup, re.DOTALL)
        assert section is not None
        assert 'md:grid-cols-2' in section[1]
        assert ('md:order-2' in section[1]) is reordered
        assert 'data-align="left"' in section[1] and 'data-shape="natural"' in section[1]
        assert ('img:src', prefix + '/media/images/fixture/portrait.webp') in HTMLReferences(section[1]).refs


def validate_exports(root: Path, frontend: Path) -> Path:
    from app.db import SessionLocal
    from app.schemas.export import ExportBuildSettings
    from app.services.export import builder
    from app.services.export.snapshot import build_export_snapshot_db

    api = StagingApi()
    seed_staging(root, api)
    page_id, baseline = exercise_payload(api)
    preview: Path | None = None
    with patch.object(builder, 'FRONTEND_ROOT', frontend), SessionLocal() as db:
        for origin, base in (('https://wendyfostercreative.com', '/'), ('https://example.github.io', '/portfolio'),
                             ('https://example.github.io', '/writing')):
            result = builder.create_static_build_placeholder_db(db, settings=ExportBuildSettings(public_site_url=origin, base_path=base))
            assert result.status == 'repo_shaped', result.model_dump()
            assert result.output_path is not None
            workspace = Path(result.output_path)
            repo = workspace / 'repo'
            snapshot_pages = json.loads((workspace / 'snapshot/pages.json').read_text())['items']
            assert sum(page['path'] == '/writing' for page in snapshot_pages) == 1
            check_rendered(repo, base)
            audit(repo, origin, base, require_asset_probe=False)
            assert (repo / 'media/images/fixture/portrait.webp').read_bytes() == (root / 'data/media/images/fixture/portrait.webp').read_bytes()
            if base == '/':
                preview = repo
            print(f'PASS CP4 {base}: Writing text, single-column layout, navigation, preserved image layouts, canonical/assets')
        after = build_export_snapshot_db(db)
        after['pages'] = [page for page in after['pages'] if page['id'] != page_id]
        assert after == baseline, 'Existing staging content or media changed'
    assert preview is not None
    return preview


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview-dir', type=Path, help='Retain validated synthetic root-domain output outside this checkout')
    args = parser.parse_args()
    preview_dir = args.preview_dir.resolve() if args.preview_dir else None
    if preview_dir is not None and (preview_dir.exists() or preview_dir.is_relative_to(REPO)):
        parser.error('--preview-dir must be a new directory outside the checkout')
    before = fingerprint(REPO / 'frontend')
    payload_before = PAYLOAD_PATH.read_bytes()
    with tempfile.TemporaryDirectory(prefix='cp4-validation-') as directory:
        root = Path(directory)
        path = os.environ.get('PATH', '/usr/local/bin:/usr/bin:/bin')
        os.environ.clear()
        os.environ.update(PATH=path, HOME=str(root / 'home'), LANG='C.UTF-8',
                          DATA_DIR=str(root / 'data'), DB_PATH=str(root / 'data/app.db'),
                          DATABASE_URL=f'sqlite:///{root}/data/app.db', FABERMAX_DEPLOY_KEY_ROOT=str(root / 'keys'),
                          ASTRO_TELEMETRY_DISABLED='1', npm_config_cache=str(root / 'npm-cache'), XDG_CACHE_HOME=str(root / 'cache'))
        Path(os.environ['HOME']).mkdir()
        frontend = root / 'frontend'
        shutil.copytree(REPO / 'frontend', frontend, ignore=shutil.ignore_patterns('node_modules', '.astro', 'dist', '.env*'))
        run(['npm', 'ci', '--no-audit', '--no-fund'], frontend)
        guard = root / 'offline.mjs'
        guard.write_text("globalThis.fetch = async (url) => { throw new Error('Unexpected build fetch: ' + url); };\n")
        os.environ['NODE_OPTIONS'] = f'--import={guard}'
        preview = validate_exports(root, frontend)
        assert fingerprint(REPO / 'frontend') == before, 'Working frontend mutated'
        assert PAYLOAD_PATH.read_bytes() == payload_before, 'Proposed payload mutated'
        if preview_dir is not None:
            shutil.copytree(preview, preview_dir)
            print(f'Synthetic preview retained: {preview_dir} (not customer content; not deployed)')
    print('PASS CP4: isolated API/database/snapshot builds; proposal remains unapplied. No browser or live-site claims.')


if __name__ == '__main__':
    main()
