from __future__ import annotations

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.cms.starters import STARTERS
from app.services.orion.site_organizer.context import build_model_input
from app.services.site_import.apply.outline import CollectionTarget
from app.services.site_import.squarespace.reader import read_squarespace_site
from tests.support.helpers.site_import import (
    BASE,
    FixtureFetcher,
    with_press_page,
    with_second_collection,
)


def _input() -> dict:
    plan = with_press_page(with_second_collection(read_squarespace_site(BASE, FixtureFetcher())))
    return build_model_input(plan, STARTERS["maker_studio"], CollectionTarget(key="jewelry", label="Jewelry"),
                             site_name="Studio Example", contact_email="hello@studio.example")


def test_every_template_is_offered_with_its_looks_and_slots() -> None:
    templates = {item["template"]: item for item in _input()["templates"]}
    assert len(templates) == len(BUILTIN_LAYOUTS)
    assert set(templates["link_list"]["looks"]) == {"stacked", "title_beside", "soft_band"}
    assert templates["link_list"]["slots"][2]["fields"][0] == {"name": "link", "kind": "link", "hint": "What to open, named as a visitor would look for it."}


def test_the_collection_is_described_with_counts_and_cover_ids() -> None:
    collection = _input()["collection"]
    assert [(item["key"], item["pieces"], item["cover"]) for item in collection["categories"]] == [("rings", 3, "c1"), ("bracelets", 3, "c2")]


def test_source_pages_carry_their_content_by_id() -> None:
    pages = {page["path"]: page for page in _input()["source_pages"]}
    assert set(pages) == {"/", "/about", "/contact", "/selected-press"}
    assert pages["/about"]["text"][1] == {"id": "t5", "type": "paragraph", "length": 36, "text": "I grew up in Nebraska. I make rings."}
    assert [document["id"] for document in pages["/selected-press"]["documents"]] == ["d1", "d2"]


def test_the_gallery_made_by_code_is_a_fixed_page() -> None:
    assert _input()["fixed_pages"] == [{"path": "/welcome", "title": "Welcome"}]


def test_each_photo_says_which_words_it_sat_with() -> None:
    home = next(page for page in _input()["source_pages"] if page["path"] == "/")
    assert home["images"][0]["under_heading"] == "t1"
