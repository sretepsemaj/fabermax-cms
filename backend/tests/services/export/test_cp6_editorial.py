"""CP6 synthetic/API/export checks. Run as a module from backend; no pytest.

Optional browser checks use an explicitly supplied, separately installed Playwright:
  --browser-tools /tmp/tools --browser-cache /tmp/browsers --reports /tmp/cp6-report
No customer database, media, credentials, live CMS server or publishing is used.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import re
import shutil
import tempfile
from pathlib import Path
from unittest.mock import patch

from tests.services.export.test_cp2_destinations import (
    REPO,
    HTMLReferences,
    audit,
    fingerprint,
    run,
)
from tests.services.export.test_cp4_writing import StagingApi, TextContent, seed_staging
from tests.services.export.test_cp5_home_statement import (
    ATTRIBUTION,
    PARAGRAPHS,
    QUOTE,
    apply_staged_proposals,
)

HOME_PROPOSAL = REPO / 'backend/tests/fixtures/content_proposals/cp6/home.update.json'


def validate_home_baseline(current: dict) -> None:
    if current != json.loads((REPO / 'backend/tests/fixtures/content_proposals/cp5/home.update.json').read_text())['content']:
        raise ValueError('Homepage differs from CP5 baseline; review before applying CP6 feedback')


def apply_home_feedback(api: StagingApi) -> None:
    """Explicitly authorized content revision, separate from theme-only updates."""
    pages = api.request('GET', '/api/admin/v1/pages')['data']['items']
    home = next(page for page in pages if page['path'] == '/')
    validate_home_baseline(home['content'])
    payload = json.loads(HOME_PROPOSAL.read_text())
    old, new = home['content']['sections'], payload['content']['sections']
    assert [(s['id'], s['type']) for s in old] == [(s['id'], s['type']) for s in new]
    for key in ('quote', 'attribution', 'paragraph_one', 'paragraph_two'):
        assert old[0]['content'][key] == new[0]['content'][key]
    for previous, revised in zip(old[1:], new[1:], strict=True):
        assert previous['content']['headline'] == revised['content']['headline']
        assert revised['layout'] == 'hero.link' and not revised['content']['image']['path']
    saved = api.request('PATCH', f"/api/admin/v1/pages/{home['id']}", payload)['data']['page']
    assert saved['content'] == payload['content']
    for key in home:
        if key not in ('content', 'updated_at'):
            assert home[key] == saved[key], key
    for page in pages:
        if page['id'] != home['id']:
            assert api.request('GET', f"/api/admin/v1/pages/{page['id']}")['data']['page'] == page
    for stale in (payload['content'], {**home['content'], 'newer_edit': True}):
        try:
            validate_home_baseline(stale)
        except ValueError:
            pass
        else:
            raise AssertionError('Stale or duplicate homepage proposal accepted')


def check_home_feedback(repo: Path, base: str) -> None:
    sections = re.findall(r'<section\b[^>]*>(.*?)</section>', (repo / 'index.html').read_text(), re.DOTALL)
    assert len(sections) == 3
    statement = sections[0]
    quotation = re.search(r'<em\b[^>]*>(.*?)</em>', statement, re.DOTALL)
    attribution = re.search(r'<figcaption\b[^>]*>(.*?)</figcaption>', statement, re.DOTALL)
    assert quotation and TextContent(quotation[1]).text == QUOTE
    assert attribution and TextContent(attribution[1]).text == ATTRIBUTION
    assert [TextContent(p).text for p in re.findall(r'<p\b[^>]*data-statement-paragraph[^>]*>(.*?)</p>', statement, re.DOTALL)] == PARAGRAPHS
    assert not HTMLReferences(statement).refs, 'Statement should have no images or links'
    prefix = '' if base == '/' else base
    for markup, label, target in zip(sections[1:], ('Wendy Foster Art', 'Wendy Foster Writing'), ('/gallery', '/writing'), strict=True):
        heading = re.search(r'<h2\b[^>]*>(.*?)</h2>', markup, re.DOTALL)
        assert heading and TextContent(heading[1]).text == label
        assert HTMLReferences(markup).refs == [('a:href', prefix + target)], 'Only the linked heading should remain'


def apply_theme(api: StagingApi) -> None:
    from app.api.endpoints.admin.header_nav import router as header_router
    from app.api.endpoints.admin.site_config import router as config_router

    api.app.include_router(config_router, prefix='/api/admin/v1/site-config')
    api.app.include_router(header_router, prefix='/api/admin/v1/header-nav')
    before = api.request('GET', '/api/admin/v1/site-config')['data']
    proposal = json.loads((REPO / 'backend/tests/fixtures/content_proposals/cp6/site-theme.patch.json').read_text())
    after = api.request('PATCH', '/api/admin/v1/site-config', proposal)['data']
    assert after['identity'] == before['identity'] and after['seo_defaults'] == before['seo_defaults']
    assert after['theme']['fonts'] == proposal['theme']['fonts']
    assert after['theme']['colors']['page'] == proposal['theme']['colors']['page']
    header = json.loads((REPO / 'backend/tests/fixtures/content_proposals/cp6/header.update.json').read_text())
    saved = api.request('PUT', '/api/admin/v1/header-nav', header)['data']
    for key in ('layout_preset', 'sticky', 'header_height', 'brand_max_logo_height', 'nav_font_size', 'nav_text_transform'):
        assert saved[key] == header[key]


def fixtures(root: Path, frontend: Path, browser_tools: Path | None, reports: Path | None) -> None:
    from PIL import Image

    from app.db import SessionLocal
    from app.models import Media
    from app.schemas.export import ExportBuildSettings
    from app.services.export import builder
    from app.services.export.snapshot import build_export_snapshot_db
    from app.services.sites.context import active_site_id

    api = StagingApi()
    seed_staging(root, api)
    content = copy.deepcopy(json.loads((REPO / 'backend/tests/fixtures/content_proposals/cp5/home.update.json').read_text())['content'])
    content['sections'] = content['sections'][1:]
    for page in api.request('GET', '/api/admin/v1/pages')['data']['items']:
        if page['path'] == '/':
            api.request('PATCH', f"/api/admin/v1/pages/{page['id']}", {'content': content})
        elif page['path'] == '/art':
            api.request('PATCH', f"/api/admin/v1/pages/{page['id']}", {'path': '/gallery'})
    for section in content['sections']:
        path = root / 'data' / section['content']['image']['path'].lstrip('/')
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new('RGB', (600, 300), 'blue').save(path, 'WEBP')
    api.request('POST', '/api/admin/v1/pages', {
        'title': 'Series', 'path': '/series', 'template': 'content', 'published': True, 'show_in_nav': True,
        'content': {'schema': 'page.sections.v1', 'sections': [{
            'id': 'series', 'type': 'thumbnail_grid', 'layout': 'thumbnail_grid.grid',
            'content': {'heading': 'Series', 'thumbnail_shape': 'natural', 'thumbnails': [{
                'image': {'path': '/media/images/fixture/portrait.webp', 'alt': 'Series image'},
                'link': {'href': '/gallery/test-artworks'},
            }]},
        }]},
    }, status=201)
    with SessionLocal() as db:
        for name, size, preset in [('portrait', (200, 400), 'vertical'), ('landscape', (400, 200), 'horizontal'), ('square', (300, 300), 'square')]:
            path = f'/media/images/fixture/art-{name}.webp'
            thumb = f'/media/images/fixture/art-{name}-cropped.webp'
            Image.new('RGB', size, 'blue').save(root / 'data' / path.lstrip('/'), 'WEBP')
            Image.new('RGB', (64, 64), 'blue').save(root / 'data' / thumb.lstrip('/'), 'WEBP')
            db.add(Media(site_id=active_site_id(db), file_key='art-' + name, media_type='image', media_role='media_image', status='published',
                         collection='gallery', category='test-artworks', slug=name, title=name.title(),
                         file_path=path, thumb_path=thumb, detail_display_preset=preset))
        db.commit()
    apply_staged_proposals(api)
    with SessionLocal() as db:
        media_before_feedback = build_export_snapshot_db(db)['media']
    apply_home_feedback(api)
    with SessionLocal() as db:
        before = build_export_snapshot_db(db)
        assert before['media'] == media_before_feedback, 'Removing homepage images must not delete media'

    apply_theme(api)
    with patch.object(builder, 'FRONTEND_ROOT', frontend), SessionLocal() as db:
        after = build_export_snapshot_db(db)
        for key in ('pages', 'media', 'site_profile'):
            assert before[key] == after[key], f'CP6 changed {key}'
        assert before['footer']['content'] == after['footer']['content']
        for base in ('/', '/portfolio'):
            result = builder.create_static_build_placeholder_db(db, settings=ExportBuildSettings(public_site_url='https://example.test', base_path=base))
            assert result.status == 'repo_shaped' and result.output_path is not None, result.model_dump()
            repo = Path(result.output_path) / 'repo'
            editor_html = repo / 'cp6-editor-fixture/index.html'
            run(['node', str(Path(__file__).with_name('cp5_editor_checks.mjs')), str(frontend), str(root / 'dom'), str(editor_html), str(HOME_PROPOSAL)], root)
            shutil.rmtree(editor_html.parent)
            check_home_feedback(repo, base)
            for file in repo.rglob('*.html'):
                html = file.read_text()
                assert html.count('<main ') == 1 and html.count('</main>') == 1
                assert 'data-site-surface="public"' in html
                assert 'Skip to content' in html
                assert 'fonts.googleapis.com' not in html
            gallery = (repo / 'gallery/index.html').read_text()
            assert 'cropped.webp' not in gallery, 'Do not use pre-cropped artwork thumbnails'
            audit(repo, 'https://example.test', base, require_asset_probe=False)
            if browser_tools:
                assert reports is not None
                run(['node', str(Path(__file__).with_name('cp6_browser_checks.mjs')), str(repo), base, str(browser_tools), str(reports / ('root' if base == '/' else 'subpath'))], root)
            assert build_export_snapshot_db(db)['pages'] == before['pages']
            print(f'PASS CP6 {base}: authorized home revision, settings API, other content/media unchanged, full-image galleries, one main landmark, local fonts and export URLs')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser-tools', type=Path)
    parser.add_argument('--browser-cache', type=Path)
    parser.add_argument('--reports', type=Path)
    args = parser.parse_args()
    if args.browser_tools and not (args.browser_cache and args.reports):
        parser.error('Browser checks require --browser-cache and --reports')
    if args.reports and args.reports.resolve().is_relative_to(REPO):
        parser.error('Keep reports outside the checkout')
    before = fingerprint(REPO / 'frontend')
    with tempfile.TemporaryDirectory(prefix='cp6-validation-') as directory:
        root = Path(directory)
        path = os.environ.get('PATH', '/usr/local/bin:/usr/bin:/bin')
        os.environ.clear()
        os.environ.update(PATH=path, HOME=str(root / 'home'), LANG='C.UTF-8', DATA_DIR=str(root / 'data'),
                          DB_PATH=str(root / 'data/app.db'), DATABASE_URL=f'sqlite:///{root}/data/app.db',
                          FABERMAX_DEPLOY_KEY_ROOT=str(root / 'keys'), ASTRO_TELEMETRY_DISABLED='1',
                          npm_config_cache=str(root / 'npm-cache'), XDG_CACHE_HOME=str(root / 'cache'))
        if args.browser_cache:
            os.environ['PLAYWRIGHT_BROWSERS_PATH'] = str(args.browser_cache.resolve())
        Path(os.environ['HOME']).mkdir()
        frontend = root / 'frontend'
        shutil.copytree(REPO / 'frontend', frontend, ignore=shutil.ignore_patterns('node_modules', '.astro', 'dist', '.env*'))
        run(['npm', 'ci', '--no-audit', '--no-fund'], frontend)
        run(['npm', 'install', '--prefix', str(root / 'dom'), '--no-save', '--package-lock=false', '--ignore-scripts', '--no-audit', '--no-fund', 'jsdom@26.1.0'], root)
        (frontend / 'src/pages/cp6-editor-fixture.astro').write_text('''---
import PageSectionsEditor from '../features/pages/sections/admin/PageSectionsEditor.astro';
import { homeSectionRegistry } from '../features/pages/templates/home/sections/registry';
import content from '../cp6-editor-content.json';
---
<form><PageSectionsEditor content={content} registry={homeSectionRegistry} template="home" /></form>
''')
        (frontend / 'src/cp6-editor-content.json').write_text(json.dumps(json.loads(HOME_PROPOSAL.read_text())['content']))
        run(['node', str(Path(__file__).with_name('cp6_theme_checks.mjs')), str(frontend)], root)
        guard = root / 'offline.mjs'
        guard.write_text("globalThis.fetch = async (url) => { throw new Error('Unexpected build fetch: ' + url); };\n")
        os.environ['NODE_OPTIONS'] = f'--import={guard}'
        fixtures(root, frontend, args.browser_tools.resolve() if args.browser_tools else None, args.reports.resolve() if args.reports else None)
    assert fingerprint(REPO / 'frontend') == before
    print('PASS CP6 isolated checks. Browser checks ' + ('included.' if args.browser_tools else 'NOT RUN.'))


if __name__ == '__main__':
    main()
