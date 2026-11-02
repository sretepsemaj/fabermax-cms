from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.schemas.page_content.contact import ContactPageContent
from app.schemas.page_content.content import ContentPageContent
from app.schemas.page_content.home import HomePageContent
from app.schemas.page_content.slot_section import SlotSection


def test_anchor_and_navigation_label_are_kept() -> None:
    section = SlotSection.model_validate({"id": "one", "type": "slot_section", "layout": "slot_section.text",
        "settings": {"anchor": "services", "nav_label": " Services "}, "content": {}})
    assert section.settings["anchor"] == "services"
    assert section.settings["nav_label"] == "Services"


@pytest.mark.parametrize("settings", [
    {"anchor": "Bad Anchor"}, {"anchor": "#work"}, {"anchor": "x" * 65}, {"anchor": []},
    {"nav_label": "Services"}, {"anchor": "work", "nav_label": " "}, {"anchor": "work", "nav_label": "x" * 61},
])
def test_invalid_anchor_settings_are_rejected(settings: dict) -> None:
    with pytest.raises(ValidationError):
        SlotSection.model_validate({"id": "one", "type": "slot_section", "layout": "slot_section.text", "settings": settings, "content": {}})


@pytest.mark.parametrize("model", [HomePageContent, ContentPageContent, ContactPageContent])
def test_duplicate_section_anchors_are_rejected(model) -> None:
    sections = [{"id": key, "type": "slot_section", "layout": "slot_section.text", "settings": {"anchor": "work"}, "content": {}}
                for key in ("one", "two")]
    with pytest.raises(ValidationError, match="unique"):
        model.model_validate({"schema": "page.sections.v1", "sections": sections})
