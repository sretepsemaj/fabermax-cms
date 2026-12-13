"""Synthetic acquisition through the real draw-before-save boundary."""
import json
from pathlib import Path

import pytest
from sqlalchemy import select

from app.models import CmsPage, Media
from app.services.export.picture_first import draw_picture_first
from app.services.site_import.apply.visibility import page_missing_parts
from app.utils.scripts import import_squarespace as cli
from tests.support.helpers.site_import import BASE
from tests.support.helpers.site_import_gate import exact_state, gate_setup
from tests.support.helpers.site_import_picture_first import (
    PictureFirstFetcher,
    dictionaries,
    picture_first_source,
    run_picture_first_cli,
)
from tests.support.helpers.site_import_saved import deny_network

FRONTEND = Path(__file__).resolve().parents[4] / 'frontend'


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    deny_network(monkeypatch)


def values(content):
    return [v for d in dictionaries(content) for k, v in d.items() if k in {'body', 'story', 'intro'} and isinstance(v, str)]


@pytest.mark.parametrize('source', ['live', 'saved'])
def test_plain_sentence_import_documents_and_reserved_item_identity(db, tmp_path, monkeypatch, source):
    bodies, assets, _ = picture_first_source()
    data = json.loads(bodies['/about?format=json'])
    data['mainContent'] = ('<h2>Artist story</h2><img src="https://images.example/about-1.png" alt="Portrait">'
        '<p>Visit <a href="/landscapes-series">the landscapes</a>, '
        '<a href="' + BASE + '/landscapes-series/old-mesa">the mesa picture</a> and '
        '<a href="https://outside.example/?a=1&amp;b=2">[the] gallery</a>.</p>'
        '<p>Write <a href="mailto:owner@example.test">to us</a> or <a href="tel:+12345">call us</a>.</p>'
        '<p>Keep <a href="javascript:alert(1)">unsafe words</a>.</p>'
        '<p>Before <a href="/s/first.pdf">First publication</a> after.</p>'
        '<p>Plain &amp; clean<br>words.</p>')
    bodies['/about?format=json'] = json.dumps(data)
    site, workspace = run_picture_first_cli(db, tmp_path, monkeypatch, bodies, assets, source=source)
    about = db.scalar(select(CmsPage).where(CmsPage.site_id == site.id, CmsPage.path == '/about'))
    prose = '\n\n'.join(values(about.content_json))
    assert '[the landscapes](/portfolios/landscapes-series)' in prose
    picture = db.scalar(select(Media).where(Media.site_id == site.id, Media.title == 'Blue Mesa'))
    route = f'/{picture.collection}/{picture.category}/{picture.slug}'
    assert f'[the mesa picture]({route})' in prose
    assert '[the gallery](https://outside.example/?a=1&b=2)' in prose
    assert 'Keep unsafe words.' in prose
    assert 'Plain & clean words.' in prose and 'Before' in prose and 'after.' in prose
    assert '<p' not in prose and 'href=' not in prose
    reports = json.loads((workspace / 'not-moved.json').read_text())
    assert any(r['page'] == '/about' and r.get('part') and 'link not moved: javascript:alert(1)' in r['reason'] for r in reports)
    issues, routes = draw_picture_first(frontend=FRONTEND, snapshot_dir=workspace / 'picture-first-snapshot')
    assert not issues
    assert f'href="{route}">the mesa picture</a>' in routes['/about']
    assert page_missing_parts('/about', about.content_json, routes['/about']) == []
    # Save-generated metadata is transport, but unknown prose is never projected away.
    about.content_json['sections'][0]['content']['values']['css'] = 'Missing unknown prose'
    assert any('Missing unknown prose' in issue['message'] for issue in page_missing_parts('/about', about.content_json, routes['/about']))
    documents = [d for d in dictionaries(about.content_json) if d.get('label') == 'First publication' and d.get('href')]
    assert len(documents) == 1 and documents[0]['href'].startswith('/media/')


def test_unsplittable_link_is_reported_before_any_mutation(db, tmp_path, monkeypatch):
    site, args, runs, _ = gate_setup(db, tmp_path, monkeypatch, 'live')
    bodies, _, _ = picture_first_source()
    data = json.loads(bodies['/about?format=json'])
    data['mainContent'] = '<p><a href="/contact">' + 'linked word ' * 500 + '</a></p>'
    bodies['/about?format=json'] = json.dumps(data)
    monkeypatch.setattr(cli, 'HttpFetcher', lambda *a, **k: PictureFirstFetcher(overrides=bodies))
    before = exact_state(db, site)
    assert cli.main(args + ['--apply', '--fresh']) == 1
    issues = json.loads((runs[-1] / 'picture-first-check.json').read_text())['issues']
    assert issues[0]['location'] == '/about'
    assert 'Unsplittable text token' in issues[0]['message']
    assert issues[0]['details']['sectionId'] and issues[0]['details']['part']
    assert exact_state(db, site) == before


@pytest.mark.parametrize('fault', ['html', 'undrawn-link'])
def test_code_refusal_precedes_fresh_mutations_and_preserves_state(db, tmp_path, monkeypatch, fault):
    site, args, runs, _ = gate_setup(db, tmp_path, monkeypatch, 'live')
    assert cli.main(args + ['--apply']) == 0
    before = exact_state(db, site)
    original = cli.build_picture_first_spec
    def poisoned(*args, **kwargs):
        spec = original(*args, **kwargs)
        if fault == 'html':
            page = next(p for p in spec.pages if p.path == '/about')
            page.content['sections'].append({'id':'injected','type':'slot_section','layout':'slot_section.text',
                                            'content':{'values':{'body':'<p>Injected code</p>'}}})
        else:
            page = next(p for p in spec.pages if p.path == '/')
            page.content['sections'][0]['content']['values']['photos'][0]['label'] = '[Undrawn label](/about)'
        return spec
    monkeypatch.setattr(cli, 'build_picture_first_spec', poisoned)
    for name in ['apply_spec','clear_site_content_db','save_redirects','stage_design_db']:
        monkeypatch.setattr(cli, name, lambda *a, **k: pytest.fail('mutation before gate'))
    assert cli.main(args + ['--apply','--fresh']) == 1
    issues = json.loads((runs[-1] / 'picture-first-check.json').read_text())['issues']
    assert any(i['message'].startswith('Code shown as words: ') and i['details'].get('sectionId') for i in issues)
    assert exact_state(db, site) == before
