from __future__ import annotations

import pytest

from app.cms.slot_layouts.errors import LayoutError
from app.cms.slot_layouts.values import check_values

SLOTS = [
    {"name": "title", "kind": "text"},
    {"name": "story", "kind": "rich_text"},
    {"name": "photo", "kind": "image"},
    {"name": "action", "kind": "link"},
    {"name": "steps", "kind": "list", "fields": [{"name": "text", "kind": "text"}]},
    {"name": "pieces", "kind": "collection", "fields": [{"name": "title", "kind": "text"}]},
]
IMAGE = {"source": "path", "path": "/media/a.webp", "alt": "Red tagua earrings"}
LINK = {"label": "See the earrings", "target_type": "external_url", "href": "/earrings"}


def test_values_for_every_kind_are_kept() -> None:
    values = check_values({
        "title": " Statement jewelry ", "story": "Line one.\\n\\nLine two.", "photo": IMAGE, "action": LINK,
        "steps": [{"text": "Pick"}, {"text": "Wear"}], "pieces": {"collection": "earrings", "limit": 6},
    }, SLOTS)

    assert values["title"] == "Statement jewelry"
    assert values["pieces"] == {"collection": "earrings", "category": None, "limit": 6}
    assert [step["text"] for step in values["steps"]] == ["Pick", "Wear"]


def test_empty_slots_are_left_out() -> None:
    assert check_values({"title": "", "photo": None}, SLOTS) == {}


@pytest.mark.parametrize(
    ("values", "message"),
    [
        ({"subtitle": "x"}, "no slot called subtitle"),
        ({"title": "x" * 301}, "at most 300"),
        ({"photo": {**IMAGE, "alt": ""}}, "needs a description"),
        ({"photo": {"path": "/a.webp"}}, "Photo: not a valid photo"),
        ({"action": {**LINK, "href": "javascript:alert(1)"}}, "must go to a page"),
        ({"action": {**LINK, "href": "data:text/html,hi"}}, "must go to a page"),
        ({"photo": {**IMAGE, "link": {**LINK, "href": "javascript:x"}}}, "must go to a page"),
        ({"steps": [{"text": "a", "extra": "b"}]}, "no slot called extra"),
        ({"steps": [{"text": "a"}] * 25}, "at most 24"),
        ({"pieces": {"collection": "Ear rings!"}}, "Pieces: choose one of the site's collections"),
        ({"pieces": {"collection": "earrings", "limit": 500}}, "between 1 and 48"),
        ({"pieces": {"collection": "earrings", "sort": "random"}}, "a collection, an optional category"),
        ({"pieces": {"collection": "earrings", "offset": -1}}, "skips between 0 and 500"),
        ({"pieces": {"collection": "earrings", "show": "tags"}}, "shows pieces or categories"),
        ({"action": {**LINK, "href": ""}}, "Action: the link needs an address"),
        ({"action": {**LINK, "label": " "}}, "Action: the button or link needs its words"),
    ],
)
def test_values_that_break_a_rule_are_refused(values: dict, message: str) -> None:
    with pytest.raises(LayoutError, match=message):
        check_values(values, SLOTS)


def test_a_collection_may_skip_its_first_pieces_for_a_second_row() -> None:
    values = check_values({"pieces": {"collection": "earrings", "limit": 12, "offset": 12}}, SLOTS)

    assert values["pieces"] == {"collection": "earrings", "category": None, "limit": 12, "offset": 12}


def test_a_collection_may_show_one_item_per_category() -> None:
    values = check_values({"pieces": {"collection": "jewelry", "limit": 8, "show": "categories"}}, SLOTS)

    assert values["pieces"] == {"collection": "jewelry", "category": None, "limit": 8, "show": "categories"}


def test_a_collection_showing_pieces_stores_no_show() -> None:
    values = check_values({"pieces": {"collection": "jewelry", "show": "pieces"}}, SLOTS)

    assert "show" not in values["pieces"]


@pytest.mark.parametrize("href", ["/about", "#contact", "https://example.com", "http://example.com", "mailto:a@b.c", "tel:+15055551234"])
def test_safe_links_are_allowed(href: str) -> None:
    assert check_values({"action": {**LINK, "href": href}}, SLOTS)["action"]["href"] == href
