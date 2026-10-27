"""CP3: synthetic DB snapshots, artwork routes, retained assets and Back links.

Run with dependencies from backend/app/requirements.txt:
  python -B backend/tests/services/export/test_cp3_routes.py
Reuses CP2's offline audit; no customer data, publication or browser execution.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

from test_cp2_destinations import REPO, add_asset_probe, audit, fingerprint, run


class ImageLinks(HTMLParser):
    def __init__(self, text: str):
        super().__init__()
        self.link = None
        self.images: dict[str, str | None] = {}
        self.feed(text)

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if tag == 'a':
            self.link = attrs.get('href')
        if tag == 'img':
            self.images[attrs['src']] = self.link

    def handle_endtag(self, tag):
        if tag == 'a':
            self.link = None


def back_link(text: str) -> str:
    links = re.findall(r'<a\b[^>]*href="([^"]+)"[^>]*>\s*Back\s*</a>', text)
    assert len(links) == 1, links
    return links[0]


def fixtures(root: Path, frontend: Path) -> None:
    from PIL import Image

    from app.db import SessionLocal, init_db
    from app.models import CmsPage, Media, SiteConfig
    from app.schemas.export import ExportBuildSettings
    from app.services.export import builder
    from app.services.sites.context import active_site_id

    builder.FRONTEND_ROOT = frontend
    init_db()
    # Asset roles carry complete route fields deliberately: metadata alone must
    # not make a logo/section image an artwork. Shadow precedes Blue in queries.
    records = [
        {'file_key': 'blue', 'collection': 'art', 'category': 'painting', 'slug': 'blue', 'title': 'Artwork Blue'},
        {'file_key': 'red', 'collection': 'art', 'category': 'painting', 'slug': 'red', 'title': 'Artwork Red'},
        {'file_key': 'statue', 'collection': 'sculpture', 'category': 'bronze', 'slug': 'statue', 'title': 'Artwork Statue'},
        {'file_key': 'corner', 'collection': 'photography', 'category': 'street', 'slug': 'corner', 'title': 'Artwork Corner'},
        {'file_key': 'logo', 'media_role': 'site_logo', 'collection': 'branding', 'category': 'logos', 'slug': 'logo'},
        {'file_key': 'home', 'media_role': 'home_image', 'collection': 'home-section', 'category': 'hero', 'slug': 'home'},
        {'file_key': 'portrait', 'media_role': 'content_image', 'collection': 'content-section', 'category': 'about', 'slug': 'portrait'},
        {'file_key': 'contact', 'media_role': 'contact_image', 'collection': 'contact-section', 'category': 'details', 'slug': 'contact'},
        {'file_key': 'shadow', 'media_role': 'content_image', 'collection': 'art', 'category': 'painting', 'slug': 'blue', 'sort_order': -1, 'title': 'Not artwork'},
        {'file_key': 'incomplete', 'collection': 'art', 'category': 'painting', 'slug': ''},
        {'file_key': 'uncategorized', 'collection': 'art', 'category': '', 'slug': 'uncategorized'},
        {'file_key': 'video', 'media_type': 'video', 'collection': 'art', 'category': 'video', 'slug': 'clip'},
        {'file_key': 'draft', 'status': 'draft', 'collection': 'draft', 'category': 'private', 'slug': 'draft'},
        {'file_key': 'deleted', 'is_deleted': True, 'collection': 'deleted', 'category': 'private', 'slug': 'deleted'},
    ]
    paths: dict[str, str] = {}
    for item in records:
        path = f"/media/images/fixture/{item['file_key']}.webp"
        file = root / 'data' / path.lstrip('/')
        file.parent.mkdir(parents=True, exist_ok=True)
        Image.new('RGB', (8, 12), 'blue').save(file, 'WEBP')
        paths[item['file_key']] = path

    def sections(image: str):
        return {'schema': 'page.sections.v1', 'sections': [{
            'id': 'hero', 'type': 'hero', 'layout': 'hero.image_right', 'content': {
                'headline': 'Synthetic CP3', 'image': {'path': paths[image], 'alt': image},
                'primary_action': {'label': 'Art', 'href': '/art'},
                'secondary_action': {'label': 'Sculpture', 'href': '/work/sculpture'},
            }}]}

    with SessionLocal() as db:
        db.add(SiteConfig(site_id=active_site_id(db), identity_json={'site_name': 'Synthetic CP3', 'logo_path': paths['logo']}, seo_defaults_json={}))
        for path, template, content in [
            ('/', 'home', sections('home')),
            ('/about', 'content', sections('portrait')),
            ('/contact', 'content', sections('contact')),
            ('/art', 'media', {'links': [{'label': 'Painting', 'url': '/art/painting'}]}),
            ('/work/sculpture', 'media', {}),
        ]:
            db.add(CmsPage(site_id=active_site_id(db), title='Synthetic ' + path, path=path, template=template, published=True, show_in_nav=True, content_json=content))
        for path in ('/sculpture', '/photography'):
            db.add(CmsPage(site_id=active_site_id(db), title='Draft gallery', path=path, template='media', published=False, content_json={}))
        for item in records:
            values = {'media_type': 'image', 'media_role': 'media_image', 'status': 'published', 'is_featured': True,
                          'file_path': paths[item['file_key']]}
            values.update(item)
            db.add(Media(site_id=active_site_id(db), **values))
        db.commit()

        categories = {'art/painting': '/art', 'sculpture/bronze': '/work/sculpture', 'photography/street': '/'}
        details = {'art/painting/blue': 'blue', 'art/painting/red': 'red',
                   'sculpture/bronze/statue': 'statue', 'photography/street/corner': 'corner'}
        page_routes = {'about', 'contact', 'art', 'work/sculpture'}
        expected_html = {'index.html', '404.html'} | {
            route + '/index.html' for route in page_routes | set(categories) | set(details)}
        published = set(paths) - {'draft', 'deleted'}
        for origin, base in [('https://wendyfostercreative.com', '/'), ('https://example.github.io', '/portfolio'),
                             ('https://example.github.io', '/about'), ('https://example.github.io', '/art')]:
            result = builder.create_static_build_placeholder_db(db, settings=ExportBuildSettings(public_site_url=origin, base_path=base))
            assert result.status == 'repo_shaped', result.model_dump()
            assert result.output_path is not None
            workspace = Path(result.output_path)
            repo = workspace / 'repo'
            actual_html = {p.relative_to(repo).as_posix() for p in repo.rglob('*.html')}
            assert actual_html == expected_html, (base, actual_html - expected_html, expected_html - actual_html)
            snapshot = json.loads((workspace / 'snapshot/media.json').read_text())['items']
            assert {item['file_key'] for item in snapshot} == published
            prefix = '' if base == '/' else base
            for key, path in paths.items():
                target = repo / path.lstrip('/')
                if key in published:
                    assert target.read_bytes() == (root / 'data' / path.lstrip('/')).read_bytes(), key
                else:
                    assert not target.exists(), key
            for route, parent in categories.items():
                text = (repo / route / 'index.html').read_text()
                assert back_link(text) == prefix + parent, (base, route, back_link(text))
            for route, key in details.items():
                text = (repo / route / 'index.html').read_text()
                assert back_link(text) == prefix + '/' + route.rsplit('/', 1)[0], (base, route)
                assert f'src="{prefix}{paths[key]}"' in text
                assert 'Not artwork' not in text
            for route in ('art', 'art/painting'):
                text = (repo / route / 'index.html').read_text()
                images = ImageLinks(text).images
                for key in ('blue', 'red'):
                    assert images[prefix + paths[key]] == prefix + '/art/painting/' + key
                assert images[prefix + paths['incomplete']] is None
                assert prefix + paths['shadow'] not in images
                assert prefix + paths['video'] not in images
                assert 'href="#"' not in text
            gallery = (repo / 'art/index.html').read_text()
            assert f'href="{prefix}/art/painting"' in gallery
            assert ImageLinks(gallery).images[prefix + paths['uncategorized']] is None
            nested = ImageLinks((repo / 'work/sculpture/index.html').read_text()).images
            assert nested[prefix + paths['statue']] == prefix + '/sculpture/bronze/statue'
            for page, key in [('index.html', 'home'), ('about/index.html', 'portrait'), ('contact/index.html', 'contact')]:
                images = ImageLinks((repo / page).read_text()).images
                assert prefix + paths[key] in images
                assert prefix + paths['logo'] in images
            audit(repo, origin, base)
            print(f'PASS CP3 {base}: exact artwork routes, correct details/Back links, nested gallery, unlinked incomplete images, retained assets')


def main() -> None:
    before = fingerprint(REPO / 'frontend')
    with tempfile.TemporaryDirectory(prefix='cp3-validation-') as directory:
        root = Path(directory)
        path = os.environ.get('PATH', '/usr/local/bin:/usr/bin:/bin')
        os.environ.clear()
        os.environ.update(PATH=path, HOME=str(root / 'home'), LANG='C.UTF-8',
                          DATA_DIR=str(root / 'data'), DB_PATH=str(root / 'data/app.db'),
                          DATABASE_URL=f'sqlite:///{root}/data/app.db', FABERMAX_DEPLOY_KEY_ROOT=str(root / 'keys'),
                          ASTRO_TELEMETRY_DISABLED='1', npm_config_cache=str(root / 'npm-cache'), XDG_CACHE_HOME=str(root / 'cache'))
        Path(os.environ['HOME']).mkdir()
        sys.path.insert(0, str(REPO / 'backend'))
        frontend = root / 'frontend'
        shutil.copytree(REPO / 'frontend', frontend, ignore=shutil.ignore_patterns('node_modules', '.astro', 'dist', '.env*'))
        run(['npm', 'ci', '--no-audit', '--no-fund'], frontend)
        guard = root / 'offline.mjs'
        guard.write_text("globalThis.fetch = async (url) => { throw new Error('Unexpected build fetch: ' + url); };\n")
        os.environ['NODE_OPTIONS'] = f'--import={guard}'
        add_asset_probe(frontend)
        fixtures(root, frontend)
        run(['node', str(Path(__file__).with_name('cp3_frontend_checks.mjs')), str(frontend)], root)
    assert fingerprint(REPO / 'frontend') == before, 'working frontend mutated'
    print('PASS CP3: isolated synthetic builds; working frontend unchanged. No browser, hosting or deployment claims.')


if __name__ == '__main__':
    main()
