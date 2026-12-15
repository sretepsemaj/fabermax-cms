import json
from importlib.resources import files

import pytest
from sqlalchemy import select

from app.models import SiteConfig
from app.services.export.snapshot import build_export_snapshot_db
from app.services.site_config.sync_fonts import sync_fonts

ADMIN = '/api/admin/v1/site-config'
PUBLIC = '/api/public/v1/site-config'


def data(response):
    assert response.status_code == 200, response.text
    return response.json()['data']


def test_look_defaults_keep_reset_and_snapshot(admin_client, client, db):
    assert data(client.get(PUBLIC))['identity']['look'] == 'picture_first'
    data(admin_client.patch(ADMIN, json={'identity': {'look': 'own'}}))
    assert data(admin_client.patch(ADMIN, json={'seo_defaults': {'title': 'Other'}}))['identity']['look'] == 'own'
    assert data(admin_client.put(ADMIN, json={'identity': {'site_name': 'Quiet'}}))['identity']['look'] == 'own'
    db.expire_all()
    assert build_export_snapshot_db(db)['site_config']['identity']['look'] == 'own'
    assert data(admin_client.patch(ADMIN, json={'identity': {'look': 'picture_first'}}))['identity']['look'] == 'picture_first'


@pytest.mark.parametrize('value', [None, 'OWN', 'classic', 1])
def test_invalid_look_atomic(admin_client, value):
    before = data(admin_client.get(ADMIN))
    assert admin_client.patch(ADMIN, json={'identity': {'look': value, 'site_name': 'Bad'}}).status_code == 422
    assert data(admin_client.get(ADMIN)) == before


@pytest.mark.parametrize('value', [
    'Georgia, "Unlisted Font", serif',
    'Georgia, "DejaVu Serif", serif; color:red',
    '"Helvetica Neue", Arial, "DejaVu Sans", sans-serif, url(https://outside.invalid/font)',
    'DejaVu Sans',
])
def test_system_stack_aliases_do_not_allow_arbitrary_fonts(admin_client, value):
    before = data(admin_client.get(ADMIN))
    for role in ['primary', 'heading', 'brand', 'nav']:
        response = admin_client.patch(ADMIN, json={'theme': {'fonts': {role: value}}})
        assert response.status_code == 422
        assert data(admin_client.get(ADMIN)) == before


def test_legacy_reads_and_changed_font_only_validation(admin_client, client, db):
    data(admin_client.get(ADMIN))
    row = db.scalars(select(SiteConfig)).one()
    row.identity_json = {**row.identity_json, 'look': 'obsolete'}
    row.theme_json = {**row.theme_json, 'fonts': {'primary': 'Retired Font, serif', 'heading': 'Unknown heading'}}
    db.commit()
    saved = data(client.get(PUBLIC))
    assert saved['identity']['look'] == 'picture_first'
    assert saved['theme']['fonts']['primary'] == 'Retired Font, serif'
    data(admin_client.patch(ADMIN, json={'seo_defaults': {'title': 'Other'}}))
    assert data(admin_client.put(ADMIN, json={'theme': {'fonts': saved['theme']['fonts']}}))['theme']['fonts'] == saved['theme']['fonts']
    for role in ['primary', 'heading', 'brand', 'nav']:
        before = data(admin_client.get(ADMIN))
        assert admin_client.patch(ADMIN, json={'identity': {'site_name': 'Bad'}, 'theme': {'fonts': {role: 'Never Listed'}}}).status_code == 422
        assert data(admin_client.get(ADMIN)) == before
    sync_fonts()
    catalogue = json.loads(files('app.services.site_config').joinpath('fonts.json').read_text())
    for font in catalogue:
        for spelling in [font['key'], font['label'], font['stack'], *font.get('aliases', [])]:
            assert data(admin_client.patch(ADMIN, json={'theme': {'fonts': {'primary': spelling}}}))['theme']['fonts']['primary'] == spelling
