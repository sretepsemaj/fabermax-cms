from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage, Media
from app.services.site_config.queries import get_site_config
from app.services.sites.context import use_site
from app.services.template_check.site import (
    THEMES,
    ensure_check_site_db,
    prepare_check_site_db,
    sample_photo,
)


def test_a_sample_photo_is_the_same_every_time() -> None:
    assert sample_photo(3) == sample_photo(3)
    assert sample_photo(3) != sample_photo(4)


def test_the_check_site_gets_its_photos_once_the_theme_and_both_pages(db: Session) -> None:
    site = ensure_check_site_db(db)
    assert ensure_check_site_db(db).id == site.id
    with use_site(site.id):
        assert prepare_check_site_db(db, "calm") == ["/templates", "/templates-long"]
        prepare_check_site_db(db, "bold")
        photos = db.execute(select(Media).where(Media.site_id == site.id)).scalars().all()
        assert len(photos) == 12 and all(photo.collection == "work" for photo in photos)
        paths = set(db.execute(select(CmsPage.path).where(CmsPage.site_id == site.id)).scalars())
        assert {"/templates", "/templates-long"} <= paths
        theme = get_site_config(db).theme.model_dump()
        assert theme["colors"]["page"]["bg"] == THEMES["bold"]["colors"]["page"]["bg"]
