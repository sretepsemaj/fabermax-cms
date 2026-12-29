from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.cms.slot_layouts.current import with_current_layouts
from app.cms.slot_layouts.html import compile_layout
from app.cms.slot_layouts.templates.showcase.gallery_strip import GALLERY_STRIP
from app.schemas.page_content.slot_section import SlotSection


@pytest.fixture
def section() -> SlotSection:
    return SlotSection.model_validate({
        "id": "projects", "type": "slot_section", "layout": GALLERY_STRIP.key,
        "settings": {"variant": "editorial"}, "content": {"values": {"photos": [{
            "photo": {"source": "path", "path": "/study.png", "alt": "Study"},
            "title": "Project", "caption": "Study", "label": "Selected",
            "link": {"label": "About", "target_type": "external_url", "href": "/about"},
        }]}},
    })


def test_editorial_is_opt_in_and_keeps_all_existing_looks() -> None:
    assert [variant.key for variant in GALLERY_STRIP.variants] == ["row", "grid", "mosaic", "editorial", "contrast"]
    assert GALLERY_STRIP.default_variant == "row"


def test_gallery_exposes_optional_project_fields_to_the_editor() -> None:
    photos = next(slot for slot in compile_layout(GALLERY_STRIP.source).slots if slot["name"] == "photos")
    assert {field["name"] for field in photos["fields"]} == {"photo", "label", "title", "caption", "link"}


@pytest.mark.parametrize("variant", ["row", "grid", "mosaic", "editorial", "contrast"])
def test_switching_looks_preserves_project_content(section: SlotSection, variant: str) -> None:
    payload = section.model_dump()
    payload["settings"]["variant"] = variant
    changed = SlotSection.model_validate(payload)
    assert changed.content.values == section.content.values


def test_old_caption_only_values_stay_unchanged(section: SlotSection) -> None:
    payload = section.model_dump()
    old = {"photo": section.content.values["photos"][0]["photo"], "caption": "Owner's original caption"}
    payload["content"]["values"]["photos"] = [old]
    saved = SlotSection.model_validate(payload)
    assert saved.content.values["photos"] == [old]


def test_missing_optional_details_are_not_filled_with_sample_claims(section: SlotSection) -> None:
    payload = section.model_dump()
    photo = section.content.values["photos"][0]["photo"]
    payload["content"]["values"]["photos"] = [{"photo": photo}]
    saved = SlotSection.model_validate(payload)
    assert saved.content.values["photos"] == [{"photo": photo}]


def test_empty_gallery_is_valid(section: SlotSection) -> None:
    payload = section.model_dump()
    payload["content"]["values"]["photos"] = []
    assert SlotSection.model_validate(payload).content.values["photos"] == []


def test_project_link_rejects_script_urls(section: SlotSection) -> None:
    payload = section.model_dump()
    payload["content"]["values"]["photos"][0]["link"]["href"] = "javascript:alert(1)"
    with pytest.raises(ValidationError):
        SlotSection.model_validate(payload)


def test_project_title_obeys_backend_text_limits(section: SlotSection) -> None:
    payload = section.model_dump()
    payload["content"]["values"]["photos"][0]["title"] = "x" * 301
    with pytest.raises(ValidationError, match="300 characters"):
        SlotSection.model_validate(payload)


def test_current_template_refresh_keeps_project_values(section: SlotSection) -> None:
    saved = section.model_dump()
    saved["content"]["source"] = "old source"
    current = with_current_layouts({"sections": [saved]})["sections"][0]
    assert current["content"]["values"] == section.content.values
    assert "photos-details" in current["content"]["source"]
