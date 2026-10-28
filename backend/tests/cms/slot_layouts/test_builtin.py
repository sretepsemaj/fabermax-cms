from __future__ import annotations

import pytest

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS, builtin_layout_list
from app.cms.slot_layouts.css import scoped_css
from app.cms.slot_layouts.html import compile_layout


@pytest.mark.parametrize("key", sorted(BUILTIN_LAYOUTS))
def test_every_built_in_layout_passes_its_own_checks(key: str) -> None:
    layout = BUILTIN_LAYOUTS[key]

    assert compile_layout(layout.source).slots
    assert scoped_css(layout.css, '[data-slot-section="x"]')


def test_the_editor_gets_each_layout_with_its_slots() -> None:
    showcase = next(item for item in builtin_layout_list() if item["key"] == "slot_section.collection_showcase")

    assert [slot["name"] for slot in showcase["slots"]] == ["title", "intro", "pieces", "action"]
