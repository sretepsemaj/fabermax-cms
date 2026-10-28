from __future__ import annotations

import pytest

from app.cms.slot_layouts.errors import LayoutError
from app.cms.slot_layouts.html import compile_layout

FEATURE = """
<section class="fm-section feature">
  <img data-slot="photo" data-kind="image">
  <div class="copy">
    <p class="fm-eyebrow" data-slot="eyebrow" data-kind="text"></p>
    <h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2>
    <div class="fm-prose" data-slot="story" data-kind="rich_text"></div>
    <a class="fm-button" data-slot="action" data-kind="link"></a>
  </div>
</section>
"""


def test_a_layout_compiles_to_a_tree_of_elements_and_classes() -> None:
    tree = compile_layout(FEATURE).tree

    assert tree[0]["tag"] == "section" and tree[0]["classes"] == ["fm-section", "feature"]
    assert tree[0]["children"][0] == {"tag": "img", "classes": [], "children": [], "slot": {"name": "photo", "kind": "image"}}


def test_the_slots_are_listed_in_order() -> None:
    slots = compile_layout(FEATURE).slots

    assert [(slot["name"], slot["kind"]) for slot in slots] == [
        ("photo", "image"), ("eyebrow", "text"), ("title", "text"), ("story", "rich_text"), ("action", "link"),
    ]


def test_a_list_slot_repeats_one_element_with_its_own_slots() -> None:
    slots = compile_layout('<ul data-slot="steps" data-kind="list"><li><h3 data-slot="title" data-kind="text"></h3>'
                           '<p data-slot="text" data-kind="text"></p></li></ul>').slots

    assert slots == [{"name": "steps", "kind": "list", "fields": [{"name": "title", "kind": "text"}, {"name": "text", "kind": "text"}]}]


def test_a_collection_item_uses_the_pieces_own_fields() -> None:
    slots = compile_layout('<div data-slot="pieces" data-kind="collection"><article>'
                           '<img data-slot="image" data-kind="image"><h3 data-slot="title" data-kind="text"></h3>'
                           '<p data-slot="price" data-kind="text"></p></article></div>').slots

    assert [field["name"] for field in slots[0]["fields"]] == ["image", "title", "price"]


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('<script>alert(1)</script>', "<script> is not allowed"),
        ('<div onclick="steal()"></div>', "onclick"),
        ('<div style="color: red"></div>', "style"),
        ('<iframe src="https://x"></iframe>', "<iframe> is not allowed"),
        ('<a href="https://x"></a>', "href"),
        ('<img src="https://x/a.png">', "src"),
        ('<img>', "must be a slot"),
        ('<h2>Hello</h2>', "no text of its own"),
        ('<h2 data-slot="title" data-kind="text">Hello</h2>', "no text of its own"),
        ('<h2 data-slot="Title!" data-kind="text"></h2>', "short name"),
        ('<h2 data-slot="title" data-kind="video"></h2>', "must be one of"),
        ('<h2 data-slot="title" data-kind="image"></h2>', "cannot be a <h2>"),
        ('<div data-slot="a" data-kind="text"><span data-slot="b" data-kind="text"></span></div>', "stays empty"),
        ('<p data-slot="x" data-kind="text"></p><p data-slot="x" data-kind="text"></p>', "two slots"),
        ('<ul data-slot="s" data-kind="list"><li></li><li></li></ul>', "exactly one element"),
        ('<ul data-slot="s" data-kind="list"><li><ul data-slot="t" data-kind="list"><li></li></ul></li></ul>', "inside another"),
        ('<div data-slot="p" data-kind="collection"><p data-slot="maker" data-kind="text"></p></div>', "collection item offers"),
        ('<div class="a b<c"></div>', "valid class"),
        ('<div><p></div>', "does not close"),
        ('<div>', "never closed"),
        ('   ', "empty"),
    ],
)
def test_what_a_layout_may_not_hold_is_refused_with_a_reason(source: str, message: str) -> None:
    with pytest.raises(LayoutError, match=message):
        compile_layout(source)


def test_comments_are_dropped() -> None:
    tree = compile_layout('<div><!-- note --><p data-slot="t" data-kind="text"></p></div>').tree

    assert [child["tag"] for child in tree[0]["children"]] == ["p"]


def test_a_very_large_layout_is_refused() -> None:
    with pytest.raises(LayoutError, match="at most"):
        compile_layout("<div></div>" * 400)
