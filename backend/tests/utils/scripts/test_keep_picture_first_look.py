"""DES-KEEP-1: plan, refusal and commit against a disposable installation."""
from uuid import uuid4

import pytest
from sqlalchemy import select

from app.models import CmsPage, FooterSettings, HeaderNavSettings, Site, SiteConfig
from app.schemas.header_nav import HeaderNavReplace
from app.utils.scripts.keep_picture_first_look import main


def seed(db, slug, design):
    site = Site(slug=slug, name=slug, public_id=str(uuid4()))
    db.add(site)
    db.flush()
    db.add(SiteConfig(site_id=site.id, identity_json={'page_design': design}, theme_json={}, seo_defaults_json={}))
    header = HeaderNavSettings(site_id=site.id, **HeaderNavReplace().model_dump())
    db.add(header)
    db.commit()
    return header


@pytest.mark.parametrize('clause', ['DES-KEEP-1'])
def test_changes_only_requested_site(db, capsys, clause):
    header = seed(db, 'kept', 'picture_first')
    other = seed(db, 'classic', 'classic')
    def snapshot():
        db.expire_all()
        return [tuple(getattr(h, col.name) for col in HeaderNavSettings.__table__.columns)
                for h in db.scalars(select(HeaderNavSettings).order_by(HeaderNavSettings.id))]
    before = snapshot()
    for slug in ['unknown', 'classic']:
        assert main(['--site', slug, '--apply']) != 0
        assert snapshot() == before
    for apply in [False, True]:
        assert main(['--site', 'kept'] + (['--apply'] if apply else [])) == 0
        out = capsys.readouterr().out
        assert 'header.layout_preset: logo-site-inline-split -> picture-first' in out
        assert 'header.sticky: True -> False' in out
        if not apply:
            assert snapshot() == before
    after = snapshot()
    assert header.layout_preset == 'picture-first' and header.sticky is False
    assert other.layout_preset == 'logo-site-inline-split' and before[-1] == after[-1]
    assert main(['--site', 'kept', '--apply']) == 0
    assert snapshot() == after and '0 changes' in capsys.readouterr().out


def test_draft_hidden_children_count_without_changing_the_menu(db):
    header = seed(db, 'parents', 'picture_first')
    other = seed(db, 'neighbour', 'picture_first')
    def family(site_id):
        parent = CmsPage(site_id=site_id, title='Group', path='/g', template='content', show_in_nav=True)
        db.add(parent)
        db.flush()
        child = CmsPage(site_id=site_id, title='Child', path='/c', template='content', nav_parent_id=parent.id,
                        published=False, show_in_nav=False, nav_order=3, nav_label='Custom')
        db.add(child)
        db.commit()
        return parent, child
    parent, child = family(header.site_id)
    neighbour, _ = family(other.site_id)
    for apply in [False, True]:
        assert main(['--site', 'parents'] + (['--apply'] if apply else [])) == 0
        db.expire_all()
        assert parent.show_children_as_dropdown is (not apply)
        assert neighbour.show_children_as_dropdown and child.show_children_as_dropdown
        assert not child.show_in_nav and not child.published and child.nav_parent_id == parent.id
        assert child.nav_label == 'Custom' and child.nav_order == 3


def test_blocker_before_mutation(db):
    header = seed(db, 'unrepresentable', 'picture_first')
    db.add(CmsPage(site_id=header.site_id, title='Home', path='/', template='home', published=True, show_in_nav=True))
    db.commit()
    assert main(['--site', 'unrepresentable', '--apply']) != 0
    db.refresh(header)
    assert header.layout_preset == 'logo-site-inline-split'
    assert db.scalar(select(FooterSettings).where(FooterSettings.site_id == header.site_id)) is None


def test_footer_only_after_header_step(db, capsys):
    header = seed(db, 'studio', 'picture_first')
    other = seed(db, 'other', 'picture_first')
    header.layout_preset = 'picture-first'
    header.brand_font_size = 'xl'  # Owner edit since the header stage.
    config = db.scalar(select(SiteConfig).where(SiteConfig.site_id == header.site_id))
    config.identity_json = {**config.identity_json, 'tagline': '  Small works  '}
    content = {'tagline': 'Old footer', 'custom_links': [{'label': 'Notes', 'href': '/notes'}],
               'social_links': [{'label': 'Studio', 'href': '/studio'}], 'copyright': {'mode': 'custom', 'text': 'Mine'}}
    footer = FooterSettings(site_id=header.site_id, enabled=False, show_site_name=False, content_json=content)
    neighbour = FooterSettings(site_id=other.site_id, enabled=False, content_json=content)
    db.add_all([footer, neighbour])
    db.commit()
    assert main(['--site', 'studio']) == 0
    db.refresh(footer)
    assert not footer.enabled and footer.content_json == content
    assert 'footer.layout_preset: brand-links-copyright -> picture-first' in capsys.readouterr().out
    for _ in range(2):
        assert main(['--site', 'studio', '--apply']) == 0
        db.expire_all()
        assert footer.enabled and footer.layout_preset == 'picture-first'
        assert not footer.show_site_name and footer.show_tagline and footer.show_page_links
        assert not any((footer.show_logo, footer.show_custom_links, footer.show_social_links, footer.show_copyright))
        assert footer.content_json == {**content, 'tagline': 'Small works'}
        assert header.brand_font_size == 'xl' and config.identity_json['tagline'] == '  Small works  '
        assert not neighbour.enabled and neighbour.content_json == content
    assert '0 changes' in capsys.readouterr().out
