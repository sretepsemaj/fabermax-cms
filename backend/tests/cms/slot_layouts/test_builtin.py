from __future__ import annotations

import importlib
from pathlib import Path

import pytest

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS, builtin_layout_list
from app.cms.slot_layouts.css import scoped_css
from app.cms.slot_layouts.html import compile_layout
from app.cms.slot_layouts.template import JOBS, MOODS, PAGE_KINDS, BuiltinLayout
from app.services.orion.templates_catalog import template_catalog


@pytest.mark.parametrize("key", sorted(BUILTIN_LAYOUTS))
def test_every_built_in_layout_passes_its_own_checks(key: str) -> None:
    layout = BUILTIN_LAYOUTS[key]

    assert compile_layout(layout.source).slots
    assert scoped_css(layout.css, '[data-slot-section="x"]')


def test_the_editor_gets_each_layout_with_its_slots() -> None:
    strip = next(item for item in builtin_layout_list() if item["key"] == "slot_section.gallery_strip")

    assert [slot["name"] for slot in strip["slots"]] == ["eyebrow", "title", "intro", "photos"]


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


@pytest.mark.parametrize("layout", list(BUILTIN_LAYOUTS.values()), ids=lambda layout: layout.key)
def test_every_template_has_a_full_card(layout: BuiltinLayout) -> None:
    assert layout.job in JOBS
    assert layout.page_kinds and set(layout.page_kinds) <= set(PAGE_KINDS)
    assert len(layout.use_when) > 20 and len(layout.avoid_when) > 10


@pytest.mark.parametrize("layout", list(BUILTIN_LAYOUTS.values()), ids=lambda layout: layout.key)
def test_every_look_has_a_mood(layout: BuiltinLayout) -> None:
    assert all(variant.mood in MOODS for variant in layout.variants)


def test_orion_is_shown_each_cards_job_pages_and_when_to_use_it() -> None:
    invite = next(item for item in template_catalog() if item["template"] == "call_to_action")
    assert (invite["job"], invite["pages"]) == ("next_step", ["home", "about", "content"])
    assert invite["use_when"] and invite["avoid_when"]
    assert invite["looks"]["accent"].endswith("(bold)")


def test_every_template_sits_in_the_folder_of_its_job() -> None:
    found = {}
    for path in (Path(__file__).resolve().parents[3] / "app/cms/slot_layouts/templates").rglob("*.py"):
        if path.name == "__init__.py":
            continue
        module = importlib.import_module(f"app.cms.slot_layouts.templates.{path.parent.name}.{path.stem}")
        for value in vars(module).values():
            if isinstance(value, BuiltinLayout):
                found[value.key] = path.parent.name
    assert set(found) == set(BUILTIN_LAYOUTS)
    assert all(found[key] == layout.job for key, layout in BUILTIN_LAYOUTS.items())


def test_a_field_is_named_by_its_card_then_by_the_common_names() -> None:
    strip = BUILTIN_LAYOUTS["slot_section.gallery_strip"]
    assert (strip.field_label("photos.link"), strip.field_label("action"), strip.field_label("intro")) == (
        "Study link (optional)", "Button", "Introduction")
    assert (strip.item_name("photos"), strip.item_name("other")) == ("photo", "item")


def test_the_editor_gets_each_fields_name_and_each_lists_item_name() -> None:
    faq = next(item for item in builtin_layout_list() if item["key"] == "slot_section.faq")
    assert faq["labels"]["questions.answer"] == "Answer" and faq["item_names"] == {"questions": "question"}
