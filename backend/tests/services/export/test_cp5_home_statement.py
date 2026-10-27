"""CP5 module checks: API staging, exact statement HTML and real editor serialization.

From backend: python -B -m tests.services.export.test_cp5_home_statement
Uses temporary DB/media/frontend paths, npm ci, and a temporary jsdom@26.1.0
installation for DOM checks. No pytest, browser, customer data or live API calls.
"""
from __future__ import annotations

import copy
import hashlib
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

PROPOSAL = REPO / 'backend/tests/fixtures/content_proposals/cp5/home.update.json'
QUOTE = 'If you have one foot in the canoe and one foot in the boat, you will end up in the river.'
ATTRIBUTION = '– Native proverb'
PARAGRAPHS = [
    'I have always been driven by two passions: visual art and creative writing. For years, I saw them as separate forms of creativity. But after meeting artists who painted and worked with clay, and writers who created advertising copy and poetry, I realized that my writing and art are one creative practice expressed in two forms.',
    'I am a writer and I am an artist and like a good relationship, the two endeavors feed and nurture each other giving one space when they need it and balance the strength of the other.',
]


def validate_baseline(current: dict, proposed: dict) -> None:
    """A whole-content PATCH must not overwrite newer edits or duplicate the intro."""
    expected = copy.deepcopy(proposed)
    expected['sections'] = expected['sections'][1:]
    if current != expected:
        raise ValueError('Homepage content differs from the proposal baseline; review it before applying')


def apply_staged_proposals(api: StagingApi) -> int:
    payload = json.loads(PROPOSAL.read_text())
    statement = payload['content']['sections'][0]
    assert statement['id'] == 'sec_home_statement' and statement['layout'] == 'hero.statement'
    content = statement['content']
    assert content['quote'] == QUOTE and content['attribution'] == ATTRIBUTION
    assert [content['paragraph_one'], content['paragraph_two']] == PARAGRAPHS
    pages = api.request('GET', '/api/admin/v1/pages')['data']['items']
    home = next(page for page in pages if page['path'] == '/')
    validate_baseline(home['content'], payload['content'])
    writing_payload = json.loads((REPO / 'backend/tests/fixtures/content_proposals/cp4/writing.create.json').read_text())
    writing = api.request('POST', '/api/admin/v1/pages', writing_payload, status=201)['data']['page']
    assert writing['published'] is False
    api.request('PATCH', f"/api/admin/v1/pages/{writing['id']}", {'published': True})
    result = api.request('PATCH', f"/api/admin/v1/pages/{home['id']}", payload)
    assert result['meta']['action'] == 'update'
    assert result['data']['page']['content'] == payload['content']
    public = api.request('GET', '/api/public/v1/pages/by-path?path=/')['data']['page']
    assert public['content'] == payload['content']
    assert public['content']['sections'][1:] == home['content']['sections']
    # No source-field rewrite beyond content, except the ordinary update timestamp.
    for key, value in home.items():
        if key not in ('content', 'updated_at'):
            assert public[key] == value, key
    for page in pages:
        if page['id'] != home['id']:
            assert api.request('GET', f"/api/admin/v1/pages/{page['id']}")['data']['page'] == page
    for changed in (public['content'], {**home['content'], 'newer_edit': True}):
        try:
            validate_baseline(changed, payload['content'])
        except ValueError:
            pass
        else:
            raise AssertionError('Stale or already-applied content was accepted')
    return home['id']


def check_home(repo: Path, base: str) -> None:
    prefix = '' if base == '/' else base
    html = (repo / 'index.html').read_text()
    sections = re.findall(r'<section\b[^>]*>(.*?)</section>', html, re.DOTALL)
    assert len(sections) == 3, 'Statement must precede exactly the two existing sections'
    first = sections[0]
    quotation = re.search(r'<blockquote\b[^>]*>.*?<em\b[^>]*>(.*?)</em>.*?</blockquote>', first, re.DOTALL)
    assert quotation and TextContent(quotation[1]).text == QUOTE
    attribution = re.search(r'<figcaption\b[^>]*>(.*?)</figcaption>', first, re.DOTALL)
    assert attribution and TextContent(attribution[1]).text == ATTRIBUTION
    paragraphs = re.findall(r'<p\b[^>]*data-statement-paragraph[^>]*>(.*?)</p>', first, re.DOTALL)
    assert [TextContent(text).text for text in paragraphs] == PARAGRAPHS
    refs = HTMLReferences(first).refs
    assert [href for kind, href in refs if kind == 'a:href'] == [prefix + '/gallery', prefix + '/writing']
    assert not any(kind == 'img:src' for kind, _ in refs), 'Do not duplicate the portrait in the statement'
    assert first.count('data-variant="text"') == 2 and 'data-variant="solid"' not in first
    originals = json.loads(PROPOSAL.read_text())['content']['sections'][1:]
    for markup, original in zip(sections[1:], originals, strict=True):
        content = original['content']
        assert content['headline'] in TextContent(markup).text
        assert ('img:src', prefix + content['image']['path']) in HTMLReferences(markup).refs
    assert (repo / 'writing/index.html').is_file()
    for route in ('index.html', 'writing/index.html'):
        header = re.search(r'<header\b[^>]*>(.*?)</header>', (repo / route).read_text(), re.DOTALL)
        assert header
        for path in ('/gallery', '/writing', '/about', '/contact'):
            assert ('a:href', prefix + path) in HTMLReferences(header[1]).refs
    assert 'data-variant="solid"' in (repo / 'image-layout/index.html').read_text(), 'Default actions changed'


def normalized_about(repo: Path) -> str:
    # Each export uses a different source directory, so Astro's generated scope
    # IDs and asset filenames change. Compare markup AND stylesheet contents,
    # normalizing only those compiler identities, not authored text or layout.
    def scopes(text: str) -> str:
        return re.sub(r'data-astro-cid-[a-z0-9]+', 'data-astro-cid-HASH', text)

    html = (repo / 'about/index.html').read_text()
    for _, value in HTMLReferences(html).refs:
        if value.startswith('/_astro/') and value.endswith('.css'):
            css = scopes((repo / value.lstrip('/')).read_text())
            digest = hashlib.sha256(css.encode()).hexdigest()
            html = html.replace(value, f'/_astro/{digest}.css')
    return scopes(html)


def fixtures(root: Path, frontend: Path) -> None:
    from PIL import Image

    from app.db import SessionLocal
    from app.schemas.export import ExportBuildSettings
    from app.services.export import builder
    from app.services.export.snapshot import build_export_snapshot_db

    api = StagingApi()
    seed_staging(root, api)
    payload = json.loads(PROPOSAL.read_text())
    original_content = copy.deepcopy(payload['content'])
    original_content['sections'] = original_content['sections'][1:]
    pages = api.request('GET', '/api/admin/v1/pages')['data']['items']
    for page in pages:
        if page['path'] == '/':
            api.request('PATCH', f"/api/admin/v1/pages/{page['id']}", {'content': original_content})
        elif page['path'] == '/art':
            api.request('PATCH', f"/api/admin/v1/pages/{page['id']}", {'path': '/gallery'})
        elif page['path'] == '/image-layout':
            content = page['content']
            content['sections'][0]['content']['primary_action'] = {'label': 'Gallery', 'href': '/gallery'}
            api.request('PATCH', f"/api/admin/v1/pages/{page['id']}", {'content': content})
    # Paths come from the proposal, but these are newly generated synthetic pixels.
    for section in original_content['sections']:
        file = root / 'data' / section['content']['image']['path'].lstrip('/')
        file.parent.mkdir(parents=True, exist_ok=True)
        Image.new('RGB', (8, 12), 'blue').save(file, 'WEBP')
    with SessionLocal() as db:
        before = build_export_snapshot_db(db)
    home_id = apply_staged_proposals(api)
    about = next(page for page in before['pages'] if page['path'] == '/about')
    about_rendered = None
    with patch.object(builder, 'FRONTEND_ROOT', frontend), SessionLocal() as db:
        # First build establishes the legacy About rendering without the new intro.
        api.request('PATCH', f'/api/admin/v1/pages/{home_id}', {'content': original_content})
        baseline = builder.create_static_build_placeholder_db(db, settings=ExportBuildSettings(public_site_url='https://wendyfostercreative.com'))
        assert baseline.status == 'repo_shaped' and baseline.output_path is not None
        about_rendered = normalized_about(Path(baseline.output_path) / 'repo')
        api.request('PATCH', f'/api/admin/v1/pages/{home_id}', payload)
        for origin, base in (('https://wendyfostercreative.com', '/'), ('https://example.github.io', '/portfolio'),
                             ('https://example.github.io', '/gallery'), ('https://example.github.io', '/writing')):
            result = builder.create_static_build_placeholder_db(db, settings=ExportBuildSettings(public_site_url=origin, base_path=base))
            assert result.status == 'repo_shaped', result.model_dump()
            assert result.output_path is not None
            repo = Path(result.output_path) / 'repo'
            check_home(repo, base)
            editor_html = repo / 'cp5-editor-fixture/index.html'
            run(['node', str(Path(__file__).with_name('cp5_editor_checks.mjs')), str(frontend), str(root / 'dom'), str(editor_html), str(PROPOSAL)], root)
            # This admin-editor fixture is test-only, never part of a public preview.
            shutil.rmtree(editor_html.parent)
            audit(repo, origin, base, require_asset_probe=False)
            if base == '/':
                current = normalized_about(repo)
                if current != about_rendered:
                    difference = next((i for i, pair in enumerate(zip(current, about_rendered)) if pair[0] != pair[1]), min(len(current), len(about_rendered)))
                    raise AssertionError(('About rendering changed', about_rendered[max(0, difference - 80):difference + 180], current[max(0, difference - 80):difference + 180]))
            print(f'PASS CP5 {base}: exact quotation/attribution/two paragraphs, Art/Writing links, existing sections and About preserved')
        after = build_export_snapshot_db(db)
        assert next(page for page in after['pages'] if page['path'] == '/about') == about
        for key in before:
            if key != 'pages':
                assert after[key] == before[key], key


def main() -> None:
    before = fingerprint(REPO / 'frontend')
    payload_before = PROPOSAL.read_bytes()
    with tempfile.TemporaryDirectory(prefix='cp5-validation-') as directory:
        root = Path(directory)
        path = os.environ.get('PATH', '/usr/local/bin:/usr/bin:/bin')
        os.environ.clear()
        os.environ.update(PATH=path, HOME=str(root / 'home'), LANG='C.UTF-8', DATA_DIR=str(root / 'data'),
                          DB_PATH=str(root / 'data/app.db'), DATABASE_URL=f'sqlite:///{root}/data/app.db',
                          FABERMAX_DEPLOY_KEY_ROOT=str(root / 'keys'), ASTRO_TELEMETRY_DISABLED='1',
                          npm_config_cache=str(root / 'npm-cache'), XDG_CACHE_HOME=str(root / 'cache'))
        Path(os.environ['HOME']).mkdir()
        frontend = root / 'frontend'
        shutil.copytree(REPO / 'frontend', frontend, ignore=shutil.ignore_patterns('node_modules', '.astro', 'dist', '.env*'))
        run(['npm', 'ci', '--no-audit', '--no-fund'], frontend)
        run(['npm', 'install', '--prefix', str(root / 'dom'), '--no-save', '--package-lock=false', '--ignore-scripts', '--no-audit', '--no-fund', 'jsdom@26.1.0'], root)
        # Exercise the real Astro server-rendered editor, not a hand-written fixture.
        (frontend / 'src/pages/cp5-editor-fixture.astro').write_text('''---
import PageSectionsEditor from '../features/pages/sections/admin/PageSectionsEditor.astro';
import { homeSectionRegistry } from '../features/pages/templates/home/sections/registry';
import content from '../cp5-editor-content.json';
---
<form><PageSectionsEditor content={content} registry={homeSectionRegistry} template="home" /></form>
''')
        (frontend / 'src/cp5-editor-content.json').write_text(json.dumps(json.loads(PROPOSAL.read_text())['content']))
        guard = root / 'offline.mjs'
        guard.write_text("globalThis.fetch = async (url) => { throw new Error('Unexpected build fetch: ' + url); };\n")
        os.environ['NODE_OPTIONS'] = f'--import={guard}'
        fixtures(root, frontend)
    assert fingerprint(REPO / 'frontend') == before, 'Working frontend mutated'
    assert PROPOSAL.read_bytes() == payload_before
    print('PASS CP5: isolated fixtures only; no customer changes, browser validation or deployment claims.')


if __name__ == '__main__':
    main()
