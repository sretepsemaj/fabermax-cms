from __future__ import annotations

import copy
from typing import Any

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cms.starters import STARTERS
from app.models import CmsPage
from app.schemas.site_import import ImportPlan
from app.services.site_import.apply.outline import (
    CollectionTarget,
    OutlineRefused,
    build_outlined_spec,
)
from app.services.site_import.apply.specs import ApplySpec, PageSpec
from app.services.site_import.apply.writer import apply_spec
from app.services.site_import.squarespace.reader import read_squarespace_site
from app.services.sites.context import use_site
from app.services.sites.setup import create_new_site
from tests.support.helpers.site_import import (
    BASE,
    PRESS_PDFS,
    FixtureFetcher,
    with_press_page,
    with_second_collection,
)
from tests.support.payloads.site_outline import OUTLINE, outline_section

TARGET = CollectionTarget(key="jewelry", label="Jewelry")


@pytest.fixture(scope="module")
def plan() -> ImportPlan:
    return with_press_page(with_second_collection(read_squarespace_site(BASE, FixtureFetcher())))


def _spec(plan: ImportPlan, outline: dict[str, Any] | None = None) -> ApplySpec:
    return build_outlined_spec(plan, outline or OUTLINE, STARTERS["maker_studio"], TARGET)


def _changed(**changes: Any) -> dict[str, Any]:
    outline = copy.deepcopy(OUTLINE)
    outline.update(changes)
    return outline


def _page(spec: ApplySpec, path: str) -> PageSpec:
    return next(page for page in spec.pages if page.path == path)


def _values(page: PageSpec, number: int) -> dict[str, Any]:
    return page.content["sections"][number]["content"]["values"]


def test_the_outlines_pages_are_made_beside_the_collections(plan: ImportPlan) -> None:
    paths = [page.path for page in _spec(plan).pages]
    assert paths[0] == "/"
    assert {"/jewelry", "/jewelry/rings", "/jewelry/bracelets", "/welcome", "/about", "/contact"} <= set(paths)
    assert "/selected-press" not in paths


def test_text_by_id_is_the_old_sites_words(plan: ImportPlan) -> None:
    about = _page(_spec(plan), "/about")
    assert _values(about, 0) == {"title": "Biography", "body": "I grew up in Nebraska. I make rings."}


def test_photos_and_covers_become_images_to_store(plan: ImportPlan) -> None:
    spec = _spec(plan)
    home = _page(spec, "/")
    assert _values(home, 0)["photo"] == {"media": "img-i1"}
    image = next(media for media in spec.media if media.key == "img-i1")
    assert image.media_role == "home_image"
    cover = _values(home, 2)["collections"][0]["photo"]["media"]
    assert any(media.key == cover and media.category == "rings" for media in spec.media)


def test_documents_are_linked_and_downloaded(plan: ImportPlan) -> None:
    spec = _spec(plan)
    links = [item["link"] for item in _values(_page(spec, "/about"), 1)["links"]]
    assert links[0] == {"document": "southwest-art-july-2008", "label": "Southwest Art, July 2008"}
    assert [document.url for document in spec.documents] == list(PRESS_PDFS)


def test_the_menu_follows_the_outline(plan: ImportPlan) -> None:
    spec = _spec(plan)
    menu = sorted((page.nav_order, page.path) for page in spec.pages if page.show_in_nav and page.nav_order and page.path.count("/") == 1)
    assert [path for _, path in menu] == ["/jewelry", "/about", "/contact"]
    assert not _page(spec, "/welcome").show_in_nav
    assert spec.menu_group is not None and spec.menu_group.paths == ["/jewelry/rings", "/jewelry/bracelets"]


def test_an_old_page_left_out_without_a_reason_is_refused(plan: ImportPlan) -> None:
    outline = copy.deepcopy(OUTLINE)
    outline["pages"][1]["from_pages"] = ["/about"]
    with pytest.raises(OutlineRefused, match="/selected-press"):
        _spec(plan, outline)


def test_a_dropped_page_with_its_reason_is_fine(plan: ImportPlan) -> None:
    outline = copy.deepcopy(OUTLINE)
    outline["pages"][1]["from_pages"] = ["/about"]
    outline["dropped"] = [{"path": "/selected-press", "reason": "Joined with About."}]
    assert _page(_spec(plan, outline), "/about")


def test_a_document_linked_from_no_page_is_refused(plan: ImportPlan) -> None:
    outline = copy.deepcopy(OUTLINE)
    outline["pages"][1]["sections"].pop()
    with pytest.raises(OutlineRefused, match="d1, d2"):
        _spec(plan, outline)


@pytest.mark.parametrize(("values", "problem"), [
    ({"title": {"text": ["t99"]}}, "no text with the id t99"),
    ({"photo": {"image": "i9"}}, "no image 'i9'"),
    ({"action": {"label": "Shop", "href": "/shop"}}, "/shop is not a page"),
    ({"subtitle": "x"}, "no slot called subtitle"),
    ({"title": "x" * 301}, "at most 300 characters"),
])
def test_values_the_site_cannot_use_are_refused_with_the_reason(plan: ImportPlan, values: dict[str, Any], problem: str) -> None:
    outline = copy.deepcopy(OUTLINE)
    outline["pages"][0]["sections"][0] = outline_section("hero", "beside", values)
    with pytest.raises(OutlineRefused, match=problem):
        _spec(plan, outline)


def test_an_unknown_template_or_look_is_refused(plan: ImportPlan) -> None:
    outline = copy.deepcopy(OUTLINE)
    outline["pages"][0]["sections"][0]["variant"] = "sideways"
    with pytest.raises(OutlineRefused, match="hero has no look 'sideways'"):
        _spec(plan, outline)
    outline["pages"][0]["sections"][0]["template"] = "carousel"
    with pytest.raises(OutlineRefused, match="no template 'carousel'"):
        _spec(plan, outline)


def test_a_path_of_the_collection_cannot_be_planned_again(plan: ImportPlan) -> None:
    outline = copy.deepcopy(OUTLINE)
    outline["pages"][1]["path"] = "/jewelry"
    with pytest.raises(OutlineRefused, match="belong to the collection"):
        _spec(plan, outline)


def test_the_outline_needs_a_home_page(plan: ImportPlan) -> None:
    outline = _changed(pages=OUTLINE["pages"][1:], dropped=[{"path": "/", "reason": "empty"}])
    with pytest.raises(OutlineRefused, match="home page at /"):
        _spec(plan, outline)


def test_old_words_left_unused_are_noted_for_the_review(plan: ImportPlan) -> None:
    notes = _spec(plan).notes
    assert any(note.startswith("/: 2 lines of the old page not used") for note in notes)


def test_an_outlined_import_saves_through_the_page_checks(db: Session, plan: ImportPlan) -> None:
    site_id = create_new_site(db, name="Studio Example").id
    with use_site(site_id):
        report = apply_spec(db, _spec(plan), FixtureFetcher())
    pages = {page.path: page for page in db.execute(select(CmsPage).where(CmsPage.site_id == site_id)).scalars()}
    assert {"/", "/jewelry", "/about", "/contact"} <= set(pages)
    assert "Stored 2 of 2 documents." in report
    about = pages["/about"].content_json
    assert about is not None and about["sections"][1]["content"]["values"]["links"][0]["link"]["href"].endswith(".pdf")


def test_a_single_id_or_wrapped_words_are_taken_as_meant(plan: ImportPlan) -> None:
    outline = copy.deepcopy(OUTLINE)
    outline["pages"][0]["sections"][0] = outline_section("hero", "beside", {"title": {"text": "Pastels"}, "intro": {"text": "t2"}})
    assert _values(_page(_spec(plan, outline), "/"), 0) == {"title": "Pastels", "intro": "Made in Santa Fe."}


def test_the_collection_comes_first_in_the_menu_whatever_the_outline_says(plan: ImportPlan) -> None:
    spec = _spec(plan, _changed(menu=["/about", "/contact"]))
    menu = sorted((page.nav_order, page.path) for page in spec.pages if page.show_in_nav and page.nav_order and page.path.count("/") == 1)
    assert [path for _, path in menu] == ["/jewelry", "/about", "/contact"]


# Under a Style whose home is photos only, the Style opens the home.

def _flow_spec(plan: ImportPlan, outline: dict[str, Any] | None = None) -> ApplySpec:
    return build_outlined_spec(plan, outline or OUTLINE, STARTERS["gallery_flow"], TARGET, site_name="Studio Example")


def _with_invitation() -> dict[str, Any]:
    outline = copy.deepcopy(OUTLINE)
    outline["pages"][0]["sections"].append(outline_section("call_to_action", "soft", {
        "title": "Get in touch", "action": {"label": "Contact", "href": "/contact"}}))
    return outline


def test_a_photo_style_opens_the_organized_home_and_keeps_its_invitation(plan: ImportPlan) -> None:
    home = _page(_flow_spec(plan, _with_invitation()), "/")

    assert [section["layout"] for section in home.content["sections"]] == [
        "slot_section.scroll_collection", "slot_section.scroll_collection", "slot_section.call_to_action",
    ]


def test_the_photo_styles_home_is_titled_with_the_sites_name(plan: ImportPlan) -> None:
    first = _page(_flow_spec(plan), "/").content["sections"][0]

    assert (first["content"]["values"]["title"], first["settings"]["heading_level"]) == ("Studio Example", "h1")


def test_the_left_out_opening_photo_is_not_imported(plan: ImportPlan) -> None:
    assert "img-i1" not in {media.key for media in _flow_spec(plan).media}


def test_a_style_with_a_worded_home_keeps_the_organized_home(plan: ImportPlan) -> None:
    home = _page(_spec(plan), "/")

    assert home.content["sections"][0]["layout"] == "slot_section.hero"


def _picture_first_home(plan: ImportPlan) -> dict[str, Any]:
    spec = build_outlined_spec(plan, _with_invitation(), STARTERS["picture_first"], TARGET, site_name="Studio Example")
    return _page(spec, "/").content


def test_picture_first_makes_the_home_one_screen(plan: ImportPlan) -> None:
    sections = _picture_first_home(plan)["sections"]

    assert [section["layout"] for section in sections] == ["slot_section.home_stage"]


def test_the_one_screen_home_holds_the_name_the_work_and_the_pages(plan: ImportPlan) -> None:
    stage = _picture_first_home(plan)["sections"][0]
    values = stage["content"]["values"]

    assert (values["name"], stage["settings"]["heading_level"]) == ("Studio Example", "h1")
    assert values["pieces"]["collection"] == TARGET.key and values["pieces"]["limit"] == 6
    assert values["action"]["href"] == f"/{TARGET.key}"
    assert values["links"][0]["link"]["href"] == f"/{TARGET.key}"
