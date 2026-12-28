"""Offline end-to-end drawings of generated pages, including starters before publication."""
import json
from pathlib import Path

import pytest
from PIL import Image
from sqlalchemy import select

from app.cms.starters import STARTERS
from app.models import CmsPage
from app.services.cms_pages._serializers import serialize_page_row
from app.services.export.picture_first import draw_picture_first
from app.services.export.snapshot import build_export_snapshot_db
from app.services.site_config.commands import ensure_site_config_row
from app.services.site_demos.blueprint import blueprint_snapshot
from app.services.site_demos.roofing.build import build_demo
from app.services.site_demos.roofing.snapshot import demo_snapshot
from app.services.site_import.web.build import build_preview
from app.services.site_import.web.mapping import build_snapshot
from app.services.site_import.web.proposal import Proposal
from app.services.site_starters.apply import apply_starter_db
from app.services.sites.context import use_site
from app.services.sites.setup import create_new_site
from tests.support.payloads.web_import import sample_capture


def assert_draws(snapshot, directory):
    assert snapshot['site']['site_config']['identity']['page_design'] == 'picture_first'
    for name, value in snapshot.items():
        (directory / f'{name}.json').write_text(json.dumps(value, default=str))
    (directory / 'manifest.json').write_text(json.dumps({'settings': {'base_path': '/', 'public_site_url': 'https://example.test'}}))
    issues, documents = draw_picture_first(frontend=Path(__file__).resolve().parents[3] / 'frontend', snapshot_dir=directory)
    assert not issues, [i.model_dump() for i in issues]
    assert documents and all(page['path'] in documents for page in snapshot['pages']['items'])


@pytest.mark.parametrize('starter', STARTERS.values(), ids=STARTERS.keys())
def test_site_and_starter_family_draw(db, tmp_path, starter):
    site = create_new_site(db, name='Workshop')
    with use_site(site.id):
        row = ensure_site_config_row(db)
        assert row.identity_json['page_design'] == 'picture_first'
        row.identity_json = {**row.identity_json, 'page_design': 'classic'}
        db.commit()
        apply_starter_db(db, starter, apply_design=bool(starter.family_key))
        assert row.identity_json['page_design'] == 'picture_first'
        snapshot = build_export_snapshot_db(db)
        drafts = list(db.scalars(select(CmsPage).where(CmsPage.site_id == site.id)))
        assert drafts and all(not page.published for page in drafts)
        assert_draws({'site': snapshot, 'media': {'items': snapshot['media']}, 'pages': {
            'items': [{**serialize_page_row(page), 'published': True} for page in drafts]}}, tmp_path)


@pytest.mark.parametrize('create', [demo_snapshot, blueprint_snapshot])
def test_fictional_demo_pages(tmp_path, create):
    assert_draws(create(), tmp_path)


def test_fictional_demo_build_is_private_and_drawn(tmp_path):
    dist = build_demo(tmp_path)
    assert 'class="h-page h-own"' in (dist / 'index.html').read_text()
    assert 'noindex' in (dist / '404.html').read_text()


def test_migration_demo_pages(tmp_path):
    images = {'photo': {'status': 'local', 'path': '/source-media/test.webp', 'width': 640, 'height': 480}}
    proposal = Proposal(site_name='Studio')
    capture = sample_capture()
    pages, _ = build_snapshot(capture, images, proposal)
    assert_draws(pages, tmp_path)
    source = tmp_path / 'capture'
    (source / 'public/source-media').mkdir(parents=True)
    Image.new('RGB', (640, 480), 'teal').save(source / 'public/source-media/test.webp')
    (source / 'capture.json').write_text(json.dumps(capture))
    (source / 'images.json').write_text(json.dumps(images))
    dist = build_preview(source, tmp_path / 'preview', proposal)
    document = (dist / 'index.html').read_text()
    assert 'class="h-page h-own"' in document and 'Private migration study' in document
