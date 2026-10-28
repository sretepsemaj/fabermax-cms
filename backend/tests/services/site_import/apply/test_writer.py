from __future__ import annotations

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage, Media
from app.schemas.cms_pages import CmsPageCreate
from app.services.cms_pages.commands import create_admin_page_db
from app.services.site_import.apply.mapping import build_apply_spec
from app.services.site_import.apply.specs import ApplySpec
from app.services.site_import.apply.writer import ImportAlreadyApplied, apply_spec
from app.services.site_import.squarespace.reader import read_squarespace_site
from app.services.sites.context import use_site
from app.services.sites.setup import create_new_site
from tests.support.helpers.site_import import BASE, FixtureFetcher


@pytest.fixture
def site_id(db: Session) -> int:
    return create_new_site(db, name="Studio Example").id


def _spec() -> ApplySpec:
    plan = read_squarespace_site(BASE, FixtureFetcher())
    return build_apply_spec(plan, site_name="Studio Example", contact_email="hello@studio.example")


def _apply(db: Session, site_id: int, fetcher: FixtureFetcher | None = None) -> list[str]:
    with use_site(site_id):
        return apply_spec(db, _spec(), fetcher or FixtureFetcher())


def _pages(db: Session, site_id: int) -> dict[str, CmsPage]:
    return {page.path: page for page in db.execute(select(CmsPage).where(CmsPage.site_id == site_id)).scalars()}


def _hero(db: Session, site_id: int) -> dict:
    content = _pages(db, site_id)["/"].content_json
    assert content is not None
    return content["sections"][0]["content"]


def test_apply_creates_every_page_published_and_in_the_menu(db: Session, site_id: int) -> None:
    _apply(db, site_id)

    pages = _pages(db, site_id)
    assert sorted(pages) == ["/", "/about", "/contact", "/rings", "/welcome"]
    assert all(page.published and page.show_in_nav for page in pages.values())


def test_apply_stores_products_as_published_images_with_prices(db: Session, site_id: int) -> None:
    _apply(db, site_id)

    rings = db.execute(
        select(Media.title, Media.price, Media.status, Media.tags_json)
        .where(Media.site_id == site_id, Media.collection == "rings")
        .order_by(Media.sort_order)
    ).all()
    assert [tuple(row) for row in rings] == [
        ("Silver Band", "$50", "published", []),
        ("Gold Band", "Sold", "published", ["sold"]),
        ("Hidden Ring", "$80", "published", []),
    ]


def test_page_images_point_at_the_stored_files(db: Session, site_id: int) -> None:
    _apply(db, site_id)

    image = _hero(db, site_id)["image"]
    assert image["path"].endswith(".webp") and image["source"] == "path"


def test_squarespace_images_are_asked_for_at_a_web_size(db: Session, site_id: int) -> None:
    fetcher = FixtureFetcher()
    with use_site(site_id):
        spec = _spec()
        spec.media[0].image_url = "https://images.squarespace-cdn.com/content/v1/a/b.jpg"
        apply_spec(db, spec, fetcher)

    assert fetcher.files[0] == "https://images.squarespace-cdn.com/content/v1/a/b.jpg?format=1500w"


def test_a_missing_image_is_reported_and_its_page_still_made(db: Session, site_id: int) -> None:
    report = _apply(db, site_id, FixtureFetcher(missing_images={"https://images.example/hero.jpg"}))

    assert any("Image left out" in line for line in report)
    assert "image" not in _hero(db, site_id)


def test_applying_twice_is_refused_before_anything_is_added(db: Session, site_id: int) -> None:
    _apply(db, site_id)
    count = db.execute(select(Media.id).where(Media.site_id == site_id)).all()

    with pytest.raises(ImportAlreadyApplied, match="rings"):
        _apply(db, site_id)

    assert db.execute(select(Media.id).where(Media.site_id == site_id)).all() == count


def test_an_existing_page_at_the_same_address_is_updated_and_others_kept(db: Session, site_id: int) -> None:
    with use_site(site_id):
        create_admin_page_db(db, CmsPageCreate.model_validate({"title": "Old about", "path": "/about", "template": "content"}))
        create_admin_page_db(db, CmsPageCreate.model_validate({"title": "Events", "path": "/events", "template": "content"}))

    _apply(db, site_id)

    pages = _pages(db, site_id)
    assert pages["/about"].title == "About"
    assert "/events" in pages
