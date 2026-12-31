from __future__ import annotations

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.cms.slot_layouts.current import with_current_layouts


def _stale(layout: str = "slot_section.link_list", variant: str = "title_beside") -> dict:
    """A section saved before its template changed: an old copy of the design, and its own values."""
    return {
        "id": "sec_cards", "type": "slot_section", "layout": layout, "settings": {"variant": variant},
        "content": {"source": "<section>old</section>", "css": "", "tree": [{"tag": "section"}], "slots": [],
                    "scoped_css": "", "values": {"title": "Series"}},
    }


def test_a_built_in_section_is_drawn_with_the_template_as_it_is_now() -> None:
    section = with_current_layouts({"sections": [_stale()]})["sections"][0]
    layout = BUILTIN_LAYOUTS["slot_section.link_list"]
    assert section["content"]["source"] == layout.source != "<section>old</section>"
    assert section["content"]["scoped_css"].startswith('[data-slot-section="sec_cards"]')
    assert section["content"]["values"] == {"title": "Series"}


def test_a_look_the_template_no_longer_has_is_drawn_as_its_default() -> None:
    section = with_current_layouts({"sections": [_stale(variant="gone")]})["sections"][0]
    assert section["settings"] == {"variant": "stacked"}


def test_current_layout_preserves_opt_in_page_heading() -> None:
    stored = _stale(layout="slot_section.text", variant="article")
    stored["settings"]["heading_level"] = "h1"
    section = with_current_layouts({"sections": [stored]})["sections"][0]
    title = section["content"]["tree"][0]["children"][0]["children"][1]
    assert title["tag"] == "h1"


def test_a_layout_the_library_no_longer_holds_is_left_as_stored() -> None:
    retired = _stale(layout="slot_section.hero")
    assert with_current_layouts({"sections": [retired]})["sections"][0] is retired


def test_other_kinds_of_section_and_content_pass_through() -> None:
    rich = {"id": "sec_text", "type": "rich_text", "layout": "rich_text.default", "content": {"body": "Hi"}}
    assert with_current_layouts({"sections": [rich]})["sections"][0] is rich
    assert with_current_layouts({"items": []}) == {"items": []}
