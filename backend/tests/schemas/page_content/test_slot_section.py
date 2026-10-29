from __future__ import annotations

from app.schemas.page_content.slot_section import SlotSection


def _section(layout: str, **settings: object) -> SlotSection:
    return SlotSection.model_validate({"id": "sec_1", "type": "slot_section", "layout": layout, "content": {}, "settings": settings})


def test_a_built_in_section_keeps_the_look_chosen() -> None:
    assert _section("slot_section.feature_split", variant="photo_right").settings["variant"] == "photo_right"


def test_a_built_in_section_without_a_look_gets_the_default() -> None:
    assert _section("slot_section.card_row").settings["variant"] == "three_across"


def test_a_look_the_layout_does_not_have_becomes_the_default() -> None:
    assert _section("slot_section.collection_showcase", variant="photo_right").settings["variant"] == "grid"


def test_other_settings_are_kept_beside_the_look() -> None:
    assert _section("slot_section.card_row", spacing="tight").settings == {"spacing": "tight", "variant": "three_across"}


def test_a_custom_layout_has_no_look() -> None:
    section = SlotSection.model_validate({
        "id": "sec_1", "type": "slot_section", "layout": "slot_section.custom",
        "content": {"source": '<p data-slot="title" data-kind="text"></p>'}, "settings": {"variant": "grid"},
    })
    assert "variant" not in section.settings
