from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage, Media
from app.services.site_import.apply.fresh import clear_site_content_db
from app.services.sites.context import use_site
from app.services.sites.setup import create_new_site
from tests.support.payloads.cms_pages import seed_page_row
from tests.support.payloads.section_builder import seed_piece


def test_starting_over_removes_every_page_and_image_of_that_site_only(db: Session) -> None:
    other = create_new_site(db, name="Other").id
    with use_site(other):
        seed_page_row(db, "/kept")
    site = create_new_site(db, name="Studio").id
    with use_site(site):
        seed_piece(db)
        parent = seed_page_row(db, "/jewelry")
        seed_page_row(db, "/jewelry/rings", nav_parent_id=parent.id)
        cleared = clear_site_content_db(db)
    assert cleared.images == 1 and cleared.pages >= 2
    assert db.execute(select(CmsPage).where(CmsPage.site_id == site)).scalars().all() == []
    assert db.execute(select(Media).where(Media.site_id == site, Media.is_deleted.is_(False))).scalars().all() == []
    assert [page.path for page in db.execute(select(CmsPage).where(CmsPage.site_id == other)).scalars()] != []
