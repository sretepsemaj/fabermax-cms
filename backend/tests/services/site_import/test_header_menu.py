"""DES-MNU-1: a real saved-source import, not just the intermediate spec."""
import subprocess
import sys

import pytest
from sqlalchemy import select

from app.models import CmsPage
from tests.support.helpers.site_import_picture_first import (
    NAV,
    picture_first_source,
    run_picture_first_cli,
)


def test_standalone_import_plan():
    # Import on a cold interpreter without the API app having preloaded page schemas.
    program = '''from app.schemas.site_import import ImportLink, ImportPage, ImportPlan
from app.services.site_import.apply.picture_first import build_picture_first_spec
plan = ImportPlan(source='squarespace', source_url='https://fixture.test', site_title='Gallery',
    navigation=[ImportLink(text='Welcome', href='https://fixture.test/')],
    pages=[ImportPage(source_url='https://fixture.test/', path='/', title='Home', kind='home')])
assert not build_picture_first_spec(plan).pages[0].show_in_nav
'''
    subprocess.run([sys.executable, '-c', program], timeout=15, check=True)


@pytest.mark.parametrize('address', ['/', '/slideshow'], ids=['DES-MNU-1-root', 'DES-MNU-1-alias'])
def test_persisted_home_menu(db, tmp_path, monkeypatch, address):
    bodies, assets, _ = picture_first_source()
    bodies['/'] = bodies['/'].replace('<a href="/contact">', f'<a href="{address}">Welcome</a><a href="/contact">')
    site, _ = run_picture_first_cli(db, tmp_path, monkeypatch, bodies, assets, source='saved')
    pages = list(db.scalars(select(CmsPage).where(CmsPage.site_id == site.id).order_by(CmsPage.nav_order)))
    home = next(p for p in pages if p.path == '/')
    assert home.nav_label is None and home.show_in_nav is False
    assert home.published and home.content_json['sections']
    assert [(p.path, p.nav_label) for p in pages if p.show_in_nav] == NAV
