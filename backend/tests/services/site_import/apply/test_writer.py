from __future__ import annotations

from pathlib import Path

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cms.starters import STARTERS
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
from app.services.menu.operations import undo_menu_change
from app.services.menu.queries import get_menu_db
from app.services.site_import.apply.mapping import build_apply_spec
from app.services.site_import.apply.onto_starter import build_starter_spec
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
    with_press_page,
    with_second_collection,
)


@pytest.fixture
def site_id(db: Session) -> int:
    return create_new_site(db, name="Studio Example").id


def _spec() -> ApplySpec:
    plan = read_squarespace_site(BASE, FixtureFetcher())
    return build_apply_spec(plan, site_name="Studio Example", contact_email="hello@studio.example")


def _apply(db: Session, site_id: int, fetcher: FixtureFetcher | None = None, *, replace: bool = False) -> list[str]:
    with use_site(site_id):
        return apply_spec(db, _spec(), fetcher or FixtureFetcher(), replace=replace)


def _live_media(db: Session, site_id: int) -> list[Media]:
    return list(db.execute(select(Media).where(Media.site_id == site_id, Media.is_deleted.is_(False))).scalars())


def _pages(db: Session, site_id: int) -> dict[str, CmsPage]:
    return {page.path: page for page in db.execute(select(CmsPage).where(CmsPage.site_id == site_id)).scalars()}


def _home_photos(db: Session, site_id: int) -> list[dict]:
    content = _pages(db, site_id)["/"].content_json
    assert content is not None
    return [entry['photo'] for entry in content['sections'][0]['content']['values']['photos']]


def test_apply_creates_every_page_published(db: Session, site_id: int) -> None:
    _apply(db, site_id)

    pages = _pages(db, site_id)
    assert sorted(pages) == ["/", "/about", "/contact", "/rings", "/rings/pieces", "/welcome", "/welcome/photos"]
    assert all(page.published for page in pages.values())


@pytest.mark.parametrize('grouped', [False, True])
def test_published_import_draws_its_collection_category_and_pictures(db: Session, site_id: int, tmp_path: Path, grouped: bool) -> None:
    if grouped:
        _apply_two_collections(db, site_id)
    else:
        _apply(db, site_id)
    with use_site(site_id):
        snapshot = build_export_snapshot_db(db)
    write_export_snapshot_files(snapshot=snapshot, snapshot_dir=tmp_path, run_id='test',
                                settings=ExportSettings(public_site_url='https://example.test'),
                                preflight=ExportPreflightResult(ready=True, summary=ExportPreflightSummary()))
    issues, docs = draw_picture_first(frontend=Path(__file__).resolve().parents[5] / 'frontend', snapshot_dir=tmp_path)
    assert not issues, [issue.model_dump() for issue in issues]
    assert all(page['path'] in docs for page in snapshot['pages'])
    for parent, category in [('/rings', 'pieces'), ('/welcome', 'photos')]:
        leaf = f'{parent}/{category}'
        assert f'href="{leaf}"' in docs[parent]
        if grouped and parent == '/rings':
            assert f'href="{leaf}"' in docs['/collections']
        pictures = [m for m in snapshot['media'] if m['collection'] == parent[1:]]
        assert pictures
        for picture in pictures:
            path = f"{leaf}/{picture['slug']}"
            assert picture['category'] == category and path in docs
            assert f'href="{path}"' in docs[leaf + '/all']
            assert picture['file_path'] in docs[path]


def test_apply_puts_each_source_page_but_home_in_the_menu(db: Session, site_id: int) -> None:
    _apply(db, site_id)

    in_menu = {path for path, page in _pages(db, site_id).items() if page.show_in_nav}
    assert in_menu == {"/about", "/contact", "/rings", "/welcome"}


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

    image = _home_photos(db, site_id)[0]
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
    assert _home_photos(db, site_id) == []


def test_applying_twice_is_refused_before_anything_is_added(db: Session, site_id: int) -> None:
    _apply(db, site_id)
    count = db.execute(select(Media.id).where(Media.site_id == site_id)).all()

    with pytest.raises(ImportAlreadyApplied, match="rings.*--replace"):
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


def test_generated_category_does_not_overwrite_an_existing_page(db: Session, site_id: int) -> None:
    with use_site(site_id):
        create_admin_page_db(db, CmsPageCreate.model_validate({
            "title": "Private notes", "path": "/rings/pieces", "template": "content",
        }))
    _apply(db, site_id)
    _apply(db, site_id, replace=True)
    pages = _pages(db, site_id)
    assert pages['/rings/pieces'].title == 'Private notes' and not pages['/rings/pieces'].published
    leaves = [p.path for p in pages.values() if p.nav_parent_id == pages['/rings'].id]
    assert leaves == ['/rings/pieces-2']
    assert {m.category for m in _live_media(db, site_id) if m.collection == 'rings'} == {'pieces-2'}


@pytest.mark.parametrize('published', [False, True])
def test_replace_preserves_owner_media_page_under_the_matching_parent(db: Session, site_id: int, published: bool) -> None:
    with use_site(site_id):
        parent = create_admin_page_db(db, CmsPageCreate.model_validate({
            'title': 'Rings', 'path': '/rings', 'template': 'media',
        }))
        owner_page = create_admin_page_db(db, CmsPageCreate.model_validate({
            'title': 'Studio notebook', 'path': '/rings/pieces', 'template': 'media', 'nav_parent_id': parent['id'],
            'published': published, 'content': {'page_header': {'intro': 'Notes for the next collection.'}},
        }))
    _apply(db, site_id)
    _apply(db, site_id, replace=True)

    pages = _pages(db, site_id)
    notebook = pages['/rings/pieces']
    assert notebook.title == 'Studio notebook'
    assert notebook.content_json == owner_page['content']
    assert notebook.published is published
    assert {p.path for p in pages.values() if p.nav_parent_id == pages['/rings'].id} == {
        '/rings/pieces', '/rings/pieces-2',
    }
    assert pages['/rings/pieces-2'].published
    assert {m.category for m in _live_media(db, site_id) if m.collection == 'rings'} == {'pieces-2'}


def test_imported_products_carry_the_pieces_category(db: Session, site_id: int) -> None:
    _apply(db, site_id)

    categories = {row.category for row in _live_media(db, site_id) if row.collection == "rings"}
    assert categories == {"pieces"}


def test_replace_swaps_the_earlier_import_without_doubling_images(db: Session, site_id: int) -> None:
    _apply(db, site_id)
    first = {row.file_key for row in _live_media(db, site_id)}

    report = _apply(db, site_id, replace=True)

    second = {row.file_key for row in _live_media(db, site_id)}
    assert len(second) == len(first) and not first & second
    assert report[0] == f"Removed {len(first)} images from the earlier import."


def test_replace_points_pages_at_the_new_images(db: Session, site_id: int) -> None:
    _apply(db, site_id)
    _apply(db, site_id, replace=True)

    live_paths = {row.file_path for row in _live_media(db, site_id)}
    assert _home_photos(db, site_id)[0]['path'] in live_paths


def test_replace_leaves_images_the_import_did_not_make(db: Session, site_id: int) -> None:
    _apply(db, site_id)
    with use_site(site_id):
        own = Media(
            site_id=site_id, file_key="logo-1", media_role="site_logo", file_path="/media/logo.webp",
            slug="logo", title="Logo", status="published",
        )
        db.add(own)
        db.commit()

    _apply(db, site_id, replace=True)

    assert "logo-1" in {row.file_key for row in _live_media(db, site_id)}


def _apply_two_collections(db: Session, site_id: int) -> list[str]:
    plan = with_second_collection(read_squarespace_site(BASE, FixtureFetcher()))
    with use_site(site_id):
        return apply_spec(db, build_apply_spec(plan, site_name="Studio Example"), FixtureFetcher())


def _menu(db: Session, site_id: int) -> list[str]:
    with use_site(site_id):
        menu = get_menu_db(db)
    return [line for item in menu.items for line in [item.label, *(f"  {child.label}" for child in item.children)]]


def test_two_imported_collections_arrive_grouped_in_the_menu(db: Session, site_id: int) -> None:
    report = _apply_two_collections(db, site_id)

    assert _menu(db, site_id) == ["Collections", "  Rings", "  Bracelets", "Welcome", "About", "Contact"]
    assert "Grouped 2 collections under 'Collections' in the menu." in report


def test_the_collections_page_is_a_gallery_hub(db: Session, site_id: int) -> None:
    _apply_two_collections(db, site_id)

    page = _pages(db, site_id)["/collections"]
    assert (page.template, page.published) == ("media", True)


def test_an_imported_group_can_be_undone_like_any_menu_change(db: Session, site_id: int) -> None:
    _apply_two_collections(db, site_id)
    with use_site(site_id):
        undo_menu_change(db)

    assert _menu(db, site_id)[:2] == ["Rings", "Bracelets"]
    assert "/collections" not in _pages(db, site_id)


def test_a_replaced_import_keeps_one_collections_group(db: Session, site_id: int) -> None:
    _apply_two_collections(db, site_id)
    plan = with_second_collection(read_squarespace_site(BASE, FixtureFetcher()))
    with use_site(site_id):
        apply_spec(db, build_apply_spec(plan, site_name="Studio Example"), FixtureFetcher(), replace=True)

    assert _menu(db, site_id)[:3] == ["Collections", "  Rings", "  Bracelets"]
    assert [path for path in _pages(db, site_id) if path.startswith("/collections")] == ["/collections"]


def _press_spec() -> ApplySpec:
    plan = with_press_page(read_squarespace_site(BASE, FixtureFetcher()))
    return build_starter_spec(plan, STARTERS["maker_studio"], site_name="Studio Example", collection="jewelry", collection_label="Jewelry")


def _press_links(db: Session, site_id: int) -> list[str]:
    content = _pages(db, site_id)["/selected-press"].content_json
    assert content is not None
    return [item["link"]["href"] for item in content["sections"][0]["content"]["values"]["links"]]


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

