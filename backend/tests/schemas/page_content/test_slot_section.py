from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.schemas.page_content.slot_section import SlotSection


def _section(layout: str, **settings: object) -> SlotSection:
    return SlotSection.model_validate({"id": "sec_1", "type": "slot_section", "layout": layout, "content": {}, "settings": settings})


def test_a_built_in_section_keeps_the_look_chosen() -> None:
    assert _section("slot_section.feature_split", variant="photo_right").settings["variant"] == "photo_right"


def test_a_built_in_section_without_a_look_gets_the_default() -> None:
    assert _section("slot_section.text").settings["variant"] == "left"


def test_a_look_the_layout_does_not_have_becomes_the_default() -> None:
    assert _section("slot_section.gallery_strip", variant="photo_right").settings["variant"] == "row"


def test_other_settings_are_kept_beside_the_look() -> None:
    assert _section("slot_section.text", spacing="tight").settings == {"spacing": "tight", "variant": "left"}


@pytest.mark.parametrize("level", ["h3", "script", "", 1, [], {}])
def test_invalid_heading_level_is_rejected(level: object) -> None:
    with pytest.raises(ValidationError, match="heading_level"):
        _section("slot_section.text", heading_level=level)


@pytest.mark.parametrize("transition", ["fade", "pin", "", None, True, {}, []])
def test_unknown_scene_transition_is_rejected(transition: object) -> None:
    with pytest.raises(ValidationError, match="transition"):
        _section("slot_section.text", transition=transition)


@pytest.mark.parametrize("transition", ["none", "scene"])
def test_scene_transition_setting_is_kept(transition: str) -> None:
    assert _section("slot_section.text", transition=transition).settings["transition"] == transition


def test_page_heading_setting_is_kept() -> None:
    section = _section("slot_section.text", heading_level="h1")
    assert section.settings["heading_level"] == "h1"


@pytest.mark.parametrize("layout", ["slot_section.custom", "slot_section.hero", "slot_section.testimonials"])
def test_a_layout_picture_first_does_not_draw_is_refused(layout: str) -> None:
    # DES-ONE-7: no hand-written layouts, and none the library no longer holds.
    with pytest.raises(ValidationError, match="layout"):
        SlotSection.model_validate({
            "id": "sec_1", "type": "slot_section", "layout": layout,
            "content": {"source": '<p data-slot="title" data-kind="text"></p>'}, "settings": {},
        })
