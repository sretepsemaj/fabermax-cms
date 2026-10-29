"""Turning the model's answer into a slot section, or a reason it was refused.

The section goes through the same checks as one saved in the admin (the
layout compiler, the CSS check, the slot values), plus what only applies
to an agent: values for slots the layout does not have, and images that
were not given, are refused rather than dropped.
"""
from __future__ import annotations

import json
from typing import Any

from pydantic import ValidationError

from app.cms.slot_layouts.builtin import CUSTOM_LAYOUT
from app.cms.slot_layouts.errors import LayoutError
from app.cms.slot_layouts.html import compile_layout
from app.schemas.page_content.slot_section import SlotSection

from .contract import COMPONENTS


class Refused(ValueError):
    """The answer cannot be used; the message says why, for the next attempt."""


def checked_section(answer: dict[str, Any], *, section_id: str, image_paths: set[str]) -> dict[str, Any]:
    try:
        values = json.loads(answer.get("values_json") or "{}")
    except json.JSONDecodeError as exc:
        raise Refused(f"values_json is not valid JSON: {exc}") from exc
    if not isinstance(values, dict):
        raise Refused("values_json must be a JSON object keyed by slot name")
    source = str(answer.get("source") or "")
    try:
        compiled = compile_layout(source)
    except LayoutError as exc:
        raise Refused(f"the layout: {exc}") from exc
    slots = compiled.slots
    invented = sorted({name for name in _classes(compiled.tree) if name.startswith("fm-") and name not in COMPONENTS})
    if invented:
        raise Refused(f"fm- is for the site's components only; rename {', '.join(invented)}")
    unknown = sorted(set(values) - {slot["name"] for slot in slots})
    if unknown:
        raise Refused(f"values_json has values for slots the layout does not have: {', '.join(unknown)}")
    values = _with_image_source(values, slots)
    strange = sorted(_image_paths(values) - image_paths)
    if strange:
        raise Refused(f"use only the images given; these were not: {', '.join(strange)}")
    try:
        section = SlotSection.model_validate({
            "id": section_id,
            "type": "slot_section",
            "layout": CUSTOM_LAYOUT,
            "content": {"source": source, "css": str(answer.get("css") or ""), "values": values},
        })
    except ValidationError as exc:
        raise Refused("; ".join(_message(error) for error in exc.errors())) from exc
    return section.model_dump(mode="json")


def _with_image_source(values: dict[str, Any], slots: list[dict[str, Any]]) -> dict[str, Any]:
    """Images are asked for as a path and a description; where the file comes from is always "path"."""
    kinds = {slot["name"]: slot for slot in slots}
    done: dict[str, Any] = {}
    for name, value in values.items():
        slot = kinds.get(name)
        if slot is None:
            # A misnamed field in a list item; the slot value check names it.
            done[name] = value
        elif slot["kind"] == "image" and isinstance(value, dict):
            value = {**value, "source": "path"}
        elif slot["kind"] == "list" and isinstance(value, list):
            value = [_with_image_source(item, slot["fields"]) if isinstance(item, dict) else item for item in value]
        done[name] = value
    return done


def _classes(nodes: list[dict[str, Any]]) -> set[str]:
    return set().union(*(set(node["classes"]) | _classes(node["children"]) for node in nodes)) if nodes else set()


def _image_paths(value: Any) -> set[str]:
    """Every image path anywhere in the values, including inside list items."""
    if isinstance(value, list):
        return set().union(*(_image_paths(item) for item in value)) if value else set()
    if not isinstance(value, dict):
        return set()
    found = {value["path"]} if value.get("source") == "path" and isinstance(value.get("path"), str) else set()
    return found.union(*(_image_paths(item) for item in value.values()))


def _message(error: Any) -> str:
    message = str(error.get("msg", ""))
    return message.removeprefix("Value error, ")
