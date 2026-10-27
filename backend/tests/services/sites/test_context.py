from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import Media
from app.schemas.cms_pages import CmsPageCreate
from app.services.cms_pages.commands import create_admin_page_db
from app.services.cms_pages.queries import list_admin_pages_db
from app.services.header_nav.commands import ensure_header_nav_row
from app.services.media.queries import list_admin_media_db
from app.services.sites.commands import create_site
from app.services.sites.context import active_site_id, use_site
from tests.support.payloads.cms_pages import page_payload


def _page(path: str, title: str) -> CmsPageCreate:
    return CmsPageCreate.model_validate({**page_payload(path), "title": title})


def test_active_site_falls_back_to_the_default_site(db: Session) -> None:
    wendy = create_site(db, name="Wendy Foster Creative")

    assert active_site_id(db) == wendy.id


def test_use_site_switches_the_active_site_for_a_block(db: Session) -> None:
    wendy = create_site(db, name="Wendy Foster Creative")
    other = create_site(db, name="FaberMax")

    with use_site(other.id):
        assert active_site_id(db) == other.id
    assert active_site_id(db) == wendy.id


def test_two_sites_can_use_the_same_page_path(db: Session) -> None:
    wendy = create_site(db, name="Wendy Foster Creative")
    other = create_site(db, name="FaberMax")

    with use_site(wendy.id):
        create_admin_page_db(db, _page("/about", "About Wendy"))
    with use_site(other.id):
        create_admin_page_db(db, _page("/about", "About FaberMax"))

    with use_site(wendy.id):
        assert [p["title"] for p in list_admin_pages_db(db)] == ["About Wendy"]
    with use_site(other.id):
        assert [p["title"] for p in list_admin_pages_db(db)] == ["About FaberMax"]


def test_each_site_has_its_own_settings_row(db: Session) -> None:
    wendy = create_site(db, name="Wendy Foster Creative")
    other = create_site(db, name="FaberMax")

    with use_site(wendy.id):
        wendy_header = ensure_header_nav_row(db)
        wendy_header.sticky = False
        db.commit()
    with use_site(other.id):
        other_header = ensure_header_nav_row(db)

    assert wendy_header.id != other_header.id
    assert (wendy_header.site_id, other_header.site_id) == (wendy.id, other.id)
    assert other_header.sticky is True


def test_media_lists_only_show_the_active_site(db: Session) -> None:
    wendy = create_site(db, name="Wendy Foster Creative")
    other = create_site(db, name="FaberMax")

    db.add(Media(site_id=wendy.id, file_key="wendy-bowl", file_path="/media/x.webp", slug="bowl"))
    db.commit()

    with use_site(wendy.id):
        assert [m["file_key"] for m in list_admin_media_db(db)] == ["wendy-bowl"]
    with use_site(other.id):
        assert list_admin_media_db(db) == []
