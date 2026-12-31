"""apply_spec writes a Picture First import (DES-ONE-6): images, documents, pages, menu places.

The source is the synthetic shop in tests/support/helpers/site_import_shop.py,
read by the real Squarespace reader: four shops and a gallery, joined under a
named collection, and a Home of doorways.
"""
from __future__ import annotations

from pathlib import Path

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import config
from app.models import CmsPage, Media
from app.schemas.cms_pages import CmsPageCreate
from app.schemas.export import (
    ExportPreflightResult,
    ExportPreflightSummary,
    ExportSettings,
)
from app.services.cms_pages.commands import create_admin_page_db
from app.services.export.picture_first import draw_picture_first
from app.services.export.snapshot import (
    build_export_snapshot_db,
    write_export_snapshot_files,
)
from app.services.menu.queries import get_menu_db
from app.services.site_import.apply.descriptions import prepare_descriptions
from app.services.site_import.apply.picture_first import build_picture_first_spec
from app.services.site_import.apply.specs import ApplySpec
from app.services.site_import.apply.writer import ImportAlreadyApplied, apply_spec
from app.services.site_import.squarespace.reader import read_squarespace_site
from app.services.sites.context import active_site, use_site
from app.services.sites.setup import create_new_site
from tests.support.helpers.site_import import (
    BASE,
    PDF_BYTES,
    PRESS_PDFS,
    FixtureFetcher,
    press_page,
    sample_plan,
)
from tests.support.helpers.site_import_shop import ShopFetcher, source

CATEGORIES = {"latest", "earrings", "necklaces", "bracelets", "tagua-line"}


@pytest.fixture
def site_id(db: Session) -> int:
    return create_new_site(db, name="Studio Example").id


@pytest.fixture(scope="module")
def shop() -> tuple[dict, set]:
    bodies, assets, _expected = source()
    return bodies, assets


def _fetcher(shop: tuple[dict, set], *, missing: set[str] | None = None) -> ShopFetcher:
    bodies, assets = shop
    return ShopFetcher(bodies, set(assets) - (missing or set()))


def _spec(shop: tuple[dict, set]) -> ApplySpec:
    plan = read_squarespace_site(BASE, _fetcher(shop))
    spec = build_picture_first_spec(plan, collection="jewelry", contact_email="hello@studio.example")
    prepare_descriptions(spec, "Studio Example")  # as the import script does before applying
    return spec


def _apply(db: Session, site_id: int, shop: tuple[dict, set], fetcher: ShopFetcher | None = None,
           *, replace: bool = False) -> list[str]:
    with use_site(site_id):
        return apply_spec(db, _spec(shop), fetcher or _fetcher(shop), replace=replace)


def _live_media(db: Session, site_id: int) -> list[Media]:
    return list(db.execute(select(Media).where(Media.site_id == site_id, Media.is_deleted.is_(False))).scalars())


def _pages(db: Session, site_id: int) -> dict[str, CmsPage]:
    return {page.path: page for page in db.execute(select(CmsPage).where(CmsPage.site_id == site_id)).scalars()}


def _door_photos(db: Session, site_id: int) -> list[dict]:
    content = _pages(db, site_id)["/"].content_json
    assert content is not None
    doors = content["sections"][0]["content"]["values"]["doors"]
    return [door["photo"] for door in doors if door.get("photo")]


def _menu(db: Session, site_id: int) -> list[str]:
    with use_site(site_id):
        menu = get_menu_db(db)
    return [line for item in menu.items for line in [item.label, *(f"  {child.label}" for child in item.children)]]


def test_apply_creates_every_page_published(db: Session, site_id: int, shop) -> None:
    _apply(db, site_id, shop)

    pages = _pages(db, site_id)
    assert sorted(pages) == sorted(page.path for page in _spec(shop).pages)
    assert {"/", "/about", "/jewelry", *(f"/jewelry/{category}" for category in CATEGORIES)} <= set(pages)
    assert all(page.published for page in pages.values())


def test_published_import_draws_its_collection_categories_and_pictures(db: Session, site_id: int, shop, tmp_path: Path) -> None:
    _apply(db, site_id, shop)
    with use_site(site_id):
        snapshot = build_export_snapshot_db(db)
    write_export_snapshot_files(snapshot=snapshot, snapshot_dir=tmp_path, run_id='test',
                                settings=ExportSettings(public_site_url='https://example.test'),
                                preflight=ExportPreflightResult(ready=True, summary=ExportPreflightSummary()))
    issues, docs = draw_picture_first(frontend=Path(__file__).resolve().parents[5] / 'frontend', snapshot_dir=tmp_path)
    assert not issues, [issue.model_dump() for issue in issues]
    assert all(page['path'] in docs for page in snapshot['pages'])
    for category in CATEGORIES:
        leaf = f'/jewelry/{category}'
        assert f'href="{leaf}"' in docs['/jewelry']
        pictures = [m for m in snapshot['media'] if m['collection'] == 'jewelry' and m['category'] == category]
        assert pictures
        for picture in pictures:
            path = f"{leaf}/{picture['slug']}"
            assert path in docs and picture['file_path'] in docs[path]


def test_apply_puts_each_source_page_but_home_in_the_menu_and_galleries_under_the_collection(
    db: Session, site_id: int, shop,
) -> None:
    _apply(db, site_id, shop)

    pages = _pages(db, site_id)
    assert not pages["/"].show_in_nav
    assert {path for path, page in pages.items() if page.nav_parent_id == pages["/jewelry"].id} == {
        f"/jewelry/{category}" for category in CATEGORIES}
    menu = _menu(db, site_id)
    assert "About" in menu and "Jewelry" in menu
    assert [line.strip() for line in menu[menu.index("Jewelry") + 1:] if line.startswith("  ")] == [
        "Latest", "Earrings", "Necklaces", "Bracelets", "Tagua Line"]


def test_the_collection_page_is_a_gallery_hub(db: Session, site_id: int, shop) -> None:
    _apply(db, site_id, shop)

    page = _pages(db, site_id)["/jewelry"]
    assert (page.template, page.published) == ("media", True)


def test_apply_stores_products_as_published_images_with_prices(db: Session, site_id: int, shop) -> None:
    _apply(db, site_id, shop)

    earrings = [row for row in _live_media(db, site_id) if row.collection == "jewelry" and row.category == "earrings"]
    assert earrings and all(row.status == "published" and row.price for row in earrings)
    expected = {(media.title, media.price) for media in _spec(shop).media if media.category == "earrings"}
    assert {(row.title, row.price) for row in earrings} == expected


def test_imported_pictures_carry_their_gallery_category(db: Session, site_id: int, shop) -> None:
    _apply(db, site_id, shop)

    assert {row.category for row in _live_media(db, site_id) if row.collection == "jewelry"} == CATEGORIES


def test_page_images_point_at_the_stored_files(db: Session, site_id: int, shop) -> None:
    _apply(db, site_id, shop)

    image = _door_photos(db, site_id)[0]
    assert image["path"].endswith(".webp") and image["source"] == "path"


def _gallery_picture(spec: ApplySpec):
    return next(media for media in spec.media if media.media_role == "media_image")


def test_squarespace_images_are_asked_for_at_a_web_size(db: Session, site_id: int, shop) -> None:
    fetcher = _fetcher(shop)
    with use_site(site_id):
        spec = _spec(shop)
        _gallery_picture(spec).image_url = "https://images.squarespace-cdn.com/content/v1/a/b.jpg"
        apply_spec(db, spec, fetcher)

    assert "https://images.squarespace-cdn.com/content/v1/a/b.jpg?format=1500w" in fetcher.files


def test_a_missing_image_is_reported_and_its_page_still_made(db: Session, site_id: int, shop) -> None:
    picture = _gallery_picture(_spec(shop))
    report = _apply(db, site_id, shop, _fetcher(shop, missing={picture.image_url}))

    assert f"Image left out: {picture.title or picture.image_url} (No synthetic asset: {picture.image_url})" in report
    assert f"/jewelry/{picture.category}" in _pages(db, site_id)
    assert picture.title not in {row.title for row in _live_media(db, site_id)}


def test_applying_twice_is_refused_before_anything_is_added(db: Session, site_id: int, shop) -> None:
    _apply(db, site_id, shop)
    count = db.execute(select(Media.id).where(Media.site_id == site_id)).all()

    with pytest.raises(ImportAlreadyApplied, match="jewelry.*--replace"):
        _apply(db, site_id, shop)

    assert db.execute(select(Media.id).where(Media.site_id == site_id)).all() == count


def test_an_existing_page_at_the_same_address_is_updated_and_others_kept(db: Session, site_id: int, shop) -> None:
    with use_site(site_id):
        create_admin_page_db(db, CmsPageCreate.model_validate({"title": "Old about", "path": "/about", "template": "content"}))
        create_admin_page_db(db, CmsPageCreate.model_validate({"title": "Events", "path": "/events", "template": "content"}))

    _apply(db, site_id, shop)

    pages = _pages(db, site_id)
    assert pages["/about"].title == "About"
    assert "/events" in pages


def test_replace_swaps_the_earlier_import_without_doubling_images(db: Session, site_id: int, shop) -> None:
    _apply(db, site_id, shop)
    first = {row.file_key for row in _live_media(db, site_id)}

    report = _apply(db, site_id, shop, replace=True)

    second = {row.file_key for row in _live_media(db, site_id)}
    assert len(second) == len(first) and not first & second
    assert report[0] == f"Removed {len(first)} images from the earlier import."


def test_replace_points_pages_at_the_new_images(db: Session, site_id: int, shop) -> None:
    _apply(db, site_id, shop)
    _apply(db, site_id, shop, replace=True)

    live_paths = {row.file_path for row in _live_media(db, site_id)}
    assert _door_photos(db, site_id)[0]['path'] in live_paths


def test_replace_leaves_images_the_import_did_not_make(db: Session, site_id: int, shop) -> None:
    _apply(db, site_id, shop)
    with use_site(site_id):
        own = Media(
            site_id=site_id, file_key="logo-1", media_role="site_logo", file_path="/media/logo.webp",
            slug="logo", title="Logo", status="published",
        )
        db.add(own)
        db.commit()

    _apply(db, site_id, shop, replace=True)

    assert "logo-1" in {row.file_key for row in _live_media(db, site_id)}


def _press_spec() -> ApplySpec:
    plan = sample_plan()
    plan = plan.model_copy(update={"pages": [*plan.pages, press_page()]})
    spec = build_picture_first_spec(plan, collection="jewelry")
    prepare_descriptions(spec, "Studio Example")
    return spec


def _press_links(db: Session, site_id: int) -> list[str]:
    content = _pages(db, site_id)["/selected-press"].content_json
    assert content is not None
    links = next(s for s in content["sections"] if s["layout"] == "slot_section.link_list")
    return [item["link"]["href"] for item in links["content"]["values"]["links"]]


def test_linked_documents_are_stored_with_the_site_and_the_links_open_them(db: Session, site_id: int) -> None:
    with use_site(site_id):
        report = apply_spec(db, _press_spec(), FixtureFetcher())
        public_id = active_site(db).public_id

    hrefs = _press_links(db, site_id)
    assert hrefs == [f"/media/sites/{public_id}/files/southwest-art-july-2008.pdf",
                     f"/media/sites/{public_id}/files/the-pastel-journal-2001.pdf"]
    assert all((config.MEDIA_DIR / href.removeprefix("/media/")).read_bytes() == PDF_BYTES for href in hrefs)
    assert "Stored 2 of 2 documents." in report


def test_a_document_that_cannot_be_downloaded_still_links_to_the_old_site(db: Session, site_id: int) -> None:
    with use_site(site_id):
        report = apply_spec(db, _press_spec(), FixtureFetcher(missing_images={PRESS_PDFS[1]}))

    assert _press_links(db, site_id)[1] == PRESS_PDFS[1]
    assert "Stored 1 of 2 documents." in report
    assert any(line.startswith("Document left on the old site: The Pastel Journal, 2001") for line in report)
