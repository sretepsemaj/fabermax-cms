"""A page as the editor sends it to Ask Orion, and the interpreter's answers about it."""
from __future__ import annotations

import json
from typing import Any

from app.schemas.page_content.slot_section import SlotSection


def slot_section(section_id: str, template: str, variant: str, values: dict[str, Any]) -> dict[str, Any]:
    return SlotSection.model_validate({
        "id": section_id, "type": "slot_section", "layout": f"slot_section.{template}",
        "settings": {"variant": variant}, "content": {"values": values},
    }).model_dump(mode="json")


def page_sections() -> list[dict[str, Any]]:
    """Three sections, as a content page might have: an introduction, a story and a call to action."""
    return [
        slot_section("sec_intro", "text", "left", {"title": "Joyce Robins", "body": "Jewelry from tagua seeds."}),
        slot_section("sec_story", "feature_split", "photo_left", {"title": "Why tagua", "story": "Tagua grows wild."}),
        slot_section("sec_cta", "call_to_action", "soft", {"title": "Get in touch"}),
    ]


def page_answer(**changes: Any) -> dict[str, Any]:
    """An answer that swaps the story to its other look and moves it first."""
    answer: dict[str, Any] = {
        "kind": "change", "summary": "The story now leads, with its photo on the right.", "question": "", "screen": "",
        "order": ["s2", "s1", "s3"],
        "updates": [{"ref": "s2", "template": "", "variant": "photo_right", "values_json": "{}"}],
        "new_sections": [],
    }
    return answer | changes


def new_section(ref: str, template: str, variant: str, values: dict[str, Any]) -> dict[str, Any]:
    return {"ref": ref, "template": template, "variant": variant, "values_json": json.dumps(values)}
