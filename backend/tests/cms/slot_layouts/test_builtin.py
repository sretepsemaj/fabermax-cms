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


@pytest.mark.parametrize("key", sorted(BUILTIN_LAYOUTS))
def test_every_look_but_the_default_is_styled_by_the_layout(key: str) -> None:
    layout = BUILTIN_LAYOUTS[key]

    assert len(layout.variants) >= 2
    assert [v.key for v in layout.variants[1:] if f'data-variant="{v.key}"' not in layout.css] == []


@pytest.mark.parametrize("key", sorted(BUILTIN_LAYOUTS))
def test_hints_and_examples_name_real_slots(key: str) -> None:
    layout = BUILTIN_LAYOUTS[key]
    names = set()
    for slot in compile_layout(layout.source).slots:
        names.add(slot["name"])
        names.update(f"{slot['name']}.{inner['name']}" for inner in slot.get("fields", []))

    assert set(layout.hints) - names == set()
    assert set(layout.examples) - names == set()


def test_the_editor_gets_each_layouts_looks_with_the_default_first() -> None:
    feature = next(item for item in builtin_layout_list() if item["key"] == "slot_section.feature_split")

    assert [variant["key"] for variant in feature["variants"]] == ["photo_left", "photo_right", "soft_band"]
