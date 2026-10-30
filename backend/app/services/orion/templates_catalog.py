"""FaberMax's templates as Orion is shown them: the card (job, pages, when to use it), its looks
with their moods, its slots and hints.

Shared by every Orion skill that chooses templates (the import organizer, the
interpreter), so they all see the same catalog.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS, BuiltinLayout
from app.cms.slot_layouts.html import compile_layout


def template_catalog() -> list[dict[str, Any]]:
    return [describe_template(layout) for layout in BUILTIN_LAYOUTS.values()]


def describe_template(layout: BuiltinLayout) -> dict[str, Any]:
    return {
        "template": layout.key.removeprefix("slot_section."),
        "label": layout.label,
        "for": layout.description,
        "job": layout.job,
        "pages": list(layout.page_kinds),
        "use_when": layout.use_when,
        "avoid_when": layout.avoid_when,
        "looks": {variant.key: f"{variant.label} ({variant.mood})" for variant in layout.variants},
        "slots": [_slot(slot, layout.hints, "") for slot in compile_layout(layout.source).slots],
    }


def _slot(slot: dict[str, Any], hints: Mapping[str, str], parent: str) -> dict[str, Any]:
    name = f"{parent}.{slot['name']}" if parent else slot["name"]
    described: dict[str, Any] = {"name": slot["name"], "kind": slot["kind"]}
    if hints.get(name):
        described["hint"] = hints[name]
    if slot.get("fields"):
        described["fields"] = [_slot(field, hints, name) for field in slot["fields"]]
    return described
