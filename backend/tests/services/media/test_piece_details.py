from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import String, inspect, select

from app.models import Media, Site
from app.services.export.snapshot import list_export_media_db
from app.services.sites.context import use_site
from tests.support.payloads.media import upload_media_item

BACKEND = Path(__file__).resolve().parents[3]
SCRIPT = BACKEND / 'app/utils/scripts/set_piece_details_from_squarespace.py'


def test_size_column_is_migrated_nullable_string64(db):
    model = Media.__table__.columns.get('size')
    assert model is not None, 'MED-SIZE-1 requires Media.size'
    assert isinstance(model.type, String)
    assert model.nullable and model.type.length == 64
    column = next((c for c in inspect(db.get_bind()).get_columns('media') if c['name'] == 'size'), None)
    assert column is not None, 'Size must ship with an applied Alembic migration'
    assert column['nullable'] and column['type'].length == 64


@pytest.mark.parametrize('value', ['19 x 26 inches (image size)', '24" X 20"', '  24"  X 20"  '])
def test_size_admin_public_and_export_round_trip(admin_client, db, value):
    item = upload_media_item(admin_client, size=value, title='Size proof', status='published', media_role='media_image', collection='gallery', category='giclees')
    assert item.get('size') == value
    key = item['file_key']
    base = f'/api/admin/v1/media/{key}'
    read = admin_client.get(base)
    assert read.status_code == 200, read.text
    assert read.json()['data']['media']['size'] == value
    kept = admin_client.post(base + '/save', data={'title': 'Changed title'})
    assert kept.status_code == 200, kept.text
    assert kept.json()['data']['media']['size'] == value
    changed = '19 x 26 inches (image size)' if value != '19 x 26 inches (image size)' else '24" X 20"'
    saved = admin_client.post(base + '/save', data={'size': changed})
    assert saved.status_code == 200, saved.text
    assert saved.json()['data']['media']['size'] == changed
    db.expire_all()
    row = db.execute(select(Media).where(Media.file_key == key)).scalar_one()
    assert row.size == changed
    response = admin_client.get('/api/public/v1/media', params={'limit': 100})
    assert response.status_code == 200, response.text
    public = next(p for p in response.json()['data']['items'] if p['file_key'] == key)
    assert public['size'] == changed
    with use_site(row.site_id):
        exported = next(p for p in list_export_media_db(db) if p['file_key'] == key)
    assert exported['size'] == changed
    cleared = admin_client.post(base + '/save', data={'size': ''})
    assert cleared.status_code == 200, cleared.text
    assert cleared.json()['data']['media']['size'] is None
    db.expire_all()
    assert db.get(Media, row.id).size is None


def test_size_input_rejects_more_than_64_characters(admin_client):
    item = upload_media_item(admin_client)
    response = admin_client.post(f"/api/admin/v1/media/{item['file_key']}/save", data={'size': 'x' * 65})
    assert response.status_code == 422, response.text


def _site(db, slug):
    site = Site(public_id=str(uuid4()), slug=slug, name=slug)
    db.add(site)
    db.flush()
    return site


def _piece(db, site, key, title, category='desert-landscapes'):
    piece = Media(site_id=site.id, file_key=key, file_path=f'/{key}.webp', title=title,
                  category=category, collection='gallery', media_type='image', media_role='media_image',
                  status='published', size=f'old-size-{key}', price=f'old-price-{key}',
                  materials_json=[f'old-medium-{key}', 'second old medium'], description=f'old-notes-{key}')
    db.add(piece)
    db.flush()
    return piece.id


def _state(db):
    db.expire_all()
    return {p.id: (p.size, p.price, list(p.materials_json), p.description, p.title, p.category, p.site_id)
            for p in db.execute(select(Media).order_by(Media.id)).scalars()}


def _run(site, folder, apply=False):
    assert SCRIPT.is_file(), 'MED-SQS-1 requires the new CLI'
    argv = [sys.executable, str(SCRIPT), '--site', site, '--folder', str(folder)]
    if apply:
        argv.append('--apply')
    result = subprocess.run(argv, cwd=BACKEND, env=dict(os.environ), text=True, capture_output=True, timeout=60, check=False)
    assert result.returncode == 0, result.stdout + '\n' + result.stderr
    return result.stdout.replace('\\"', '"')


def _check_report(report):
    for value in ['Golden  Mesa', 'Reverse', 'Print', 'Empty', 'Missing', 'Duplicate',
                  '19 x 26 inches (image size)', '$ 4,600 - framed', '$4,200.00', 'PASTEL',
                  '24" X 20"', '$800', 'Giclee on Paper', 'Limited Edition of 65, Unframed',
                  'old-size-a', 'old-price-a', 'old-medium-a', 'old-notes-a']:
        # Title whitespace is normalized for lookup, so either source or stored title is sufficient.
        assert ' '.join(value.split()) in ' '.join(report.split()), (value, report)
    for value in ['before', 'after', 'unmatched', 'ambiguous', 'empty', 'total']:
        assert value in report.lower(), (value, report)
    assert '$ 4,600 - framed' in report, 'Report must retain price spacing'


@pytest.mark.parametrize('body', [
    '<p>19 x 26 inches (image size)</p><p>$ 4,600 - framed</p><p>PASTEL</p>',
    '<p><strong>PASTEL</strong><br/>$&nbsp;4,600 - framed<br>19 x 26 inches (image size)</p>',
])
def test_cli_dry_run_and_apply_match_exactly_and_stay_in_site_and_category(db, tmp_path, body):
    assert 'size' in Media.__table__.columns, 'Size must exist before recovery can work'
    site = _site(db, 'mary-silverwood')
    other = _site(db, 'another-artist')
    ids = {
        'a': _piece(db, site, 'a', '  Golden  Mesa  '),
        'b': _piece(db, site, 'b', 'Reverse'),
        'c': _piece(db, site, 'c', 'Print', 'giclees'),
        'empty': _piece(db, site, 'empty', 'Empty'),
        'html_empty': _piece(db, site, 'html-empty', 'HTML Empty'),
        'dup1': _piece(db, site, 'dup1', 'Duplicate'),
        'dup2': _piece(db, site, 'dup2', '  DUPLICATE '),
        'category': _piece(db, site, 'category', 'Golden Mesa', 'untouched'),
        'site': _piece(db, other, 'other-site', 'Golden Mesa'),
    }
    db.commit()
    folder = tmp_path / 'galleries'
    folder.mkdir()
    items = [
        {'title': ' golden   MESA ', 'body': body},
        {'title': 'Reverse', 'body': '<p>$4,200.00</p><p>PASTEL</p><p>19 x 26 inches (image size)</p>'},
        {'title': 'Empty', 'body': ''},
        {'title': 'HTML Empty', 'body': '<p>&nbsp;</p><br />'},
        {'title': 'Missing', 'body': body},
        {'title': 'Duplicate', 'body': body},
    ]
    (folder / 'desert-landscapes-series.json').write_text(json.dumps({'items': items}), encoding='utf-8')
    (folder / 'giclees.json').write_text(json.dumps({'items': [
        {'title': 'Print', 'body': '<p>24&quot; X 20&quot;, $800, Giclee on Paper, Limited Edition of 65, Unframed</p>'}
    ]}), encoding='utf-8')
    before = _state(db)
    dry = _run('mary-silverwood', folder)
    _check_report(dry)
    assert _state(db) == before, 'Dry run must not persist any details'
    applied = _run('mary-silverwood', folder, apply=True)
    _check_report(applied)
    after = _state(db)
    expected = dict(before)
    for key, details in {
        'a': ('19 x 26 inches (image size)', '$ 4,600 - framed', ['PASTEL'], ''),
        'b': ('19 x 26 inches (image size)', '$4,200.00', ['PASTEL'], ''),
        'c': ('24" X 20"', '$800', ['Giclee on Paper'], 'Limited Edition of 65, Unframed'),
    }.items():
        expected[ids[key]] = details + before[ids[key]][4:]
    assert after == expected
    assert after[ids['a']][1].encode() == b'$ 4,600 - framed'
    assert after[ids['a']][2][0].encode() == b'PASTEL'


def test_import_preserves_internal_detail_spaces(db, tmp_path):
    assert 'size' in Media.__table__.columns
    site = _site(db, 'spacing-proof')
    ident = _piece(db, site, 'spacing', 'Spacing')
    db.commit()
    folder = tmp_path / 'spacing'
    folder.mkdir()
    (folder / 'desert-landscapes-series.json').write_text(json.dumps({'items': [
        {'title': 'Spacing', 'body': '<p>  19  x 26 inches (image size)  </p><p>$ 4,600 - framed</p><p>PASTEL  ON PAPER</p>'}
    ]}), encoding='utf-8')
    _run('spacing-proof', folder, apply=True)
    value = _state(db)[ident]
    assert value[:4] == ('19  x 26 inches (image size)', '$ 4,600 - framed', ['PASTEL  ON PAPER'], '')
