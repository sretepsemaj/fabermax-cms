"""Carrying out the interpreter's answer on the page's sections, or the reasons it cannot be.

The answer names sections by ref (s1 for the page's first, n1 for a new
one) and photos by id (m1). Code makes the change: the new order, a look or
template changed, slots filled. Each changed or new section then goes
through the same checks as a save in the admin; sections the answer does
not touch come back exactly as they were sent.
"""
from __future__ import annotations

import json
import uuid
from typing import Any

from pydantic import ValidationError

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS, BuiltinLayout
from app.cms.slot_layouts.html import compile_layout
from app.schemas.page_content.slot_section import SlotSection

from .context import Refs

_MAX_PROBLEMS = 10


class Refused(ValueError):
    """The answer cannot be carried out; the message says why, for the next attempt."""


def apply_answer(answer: dict[str, Any], refs: Refs) -> tuple[list[dict[str, Any]], list[str]]:
    """The page's sections after the change, and a line for each thing that changed."""
    problems: list[str] = []
    new_refs = {str(item.get("ref")): item for item in answer.get("new_sections") or []}
    order = [str(ref) for ref in answer.get("order") or []]
    unknown = [ref for ref in order if ref not in refs.sections and ref not in new_refs]
    if unknown:
        problems.append(f"order names sections that do not exist: {', '.join(unknown)}")
    twice = sorted({ref for ref in order if order.count(ref) > 1})
    if twice:
        problems.append(f"order names a section twice: {', '.join(twice)}")
    if not order:
        problems.append("order is empty: list every section the page keeps, by ref")
    updates = {str(item.get("ref")): item for item in answer.get("updates") or []}
    built: dict[str, dict[str, Any]] = {}
    changes: list[str] = []
    for ref, update in updates.items():
        section = refs.sections.get(ref)
        if section is None:
            problems.append(f"updates names {ref}, which is not a section of the page")
            continue
        try:
            built[ref], line = _updated(ref, section, update, refs)
            changes.append(line)
        except Refused as exc:
            problems.append(str(exc))
    for ref, item in new_refs.items():
        try:
            built[ref] = _new(ref, item, refs)
            changes.append(f"Added {_label(built[ref])}.")
        except Refused as exc:
            problems.append(str(exc))
    if problems:
        raise Refused("; ".join(problems[:_MAX_PROBLEMS]))
    removed = [ref for ref in refs.sections if ref not in order]
    changes += [f"Removed {_label(refs.sections[ref])}." for ref in removed]
    kept = [ref for ref in order if ref in refs.sections]
    if kept != [ref for ref in refs.sections if ref in kept]:
        changes.append("Changed the order of the sections.")
    return [built.get(ref) or refs.sections[ref] for ref in order], changes


def _updated(ref: str, section: dict[str, Any], update: dict[str, Any], refs: Refs) -> tuple[dict[str, Any], str]:
    current = BUILTIN_LAYOUTS.get(str(section.get("layout") or ""))
    if section.get("type") != "slot_section" or current is None:
        raise Refused(f"{ref} is an older kind of section: it can be moved or removed, not changed")
    template = str(update.get("template") or "") or current.key.removeprefix("slot_section.")
    layout = _layout(template, ref)
    old_values = dict((section.get("content") or {}).get("values") or {})
    if layout is not current:
        slots = {slot["name"] for slot in compile_layout(layout.source).slots}
        old_values = {name: value for name, value in old_values.items() if name in slots}
    variant = str(update.get("variant") or "") or ((section.get("settings") or {}).get("variant") if layout is current else "")
    variant = variant or layout.default_variant
    previous = dict((section.get("content") or {}).get("values") or {})
    raw = _parse(update, ref)
    # Content the new template has no place for, named with null: dropped on purpose.
    new_slots = {slot["name"] for slot in compile_layout(layout.source).slots}
    discarded = {name for name, value in raw.items() if value is None and name in previous and name not in new_slots}
    changed = _filled({name: value for name, value in raw.items() if name not in discarded},
                      compile_layout(layout.source).slots, refs, f"{ref} ({template})", previous)
    lost = [name for name in _lost(current, layout, section, changed) if name not in discarded]
    if lost:
        raise Refused(f"{ref}: {layout.key.removeprefix('slot_section.')} has no place for its {', '.join(lost)}, which would be lost; "
                      "keep its template and choose among its own looks, carry the content over, or set it to null to drop it")
    values = {name: value for name, value in {**old_values, **changed}.items() if value is not None}
    made = _checked(str(section["id"]), layout, variant, values, ref)
    if layout is not current:
        line = f"Changed {_label(section)} to {layout.label}."
    elif variant != (section.get("settings") or {}).get("variant"):
        look = next((item.label for item in layout.variants if item.key == variant), variant)
        line = f"New look for {_label(section)} ({look.lower()})."
    else:
        line = f"Changed {_label(section)}."
    return made, line


def _lost(current: BuiltinLayout, layout: BuiltinLayout, section: dict[str, Any], changed: dict[str, Any]) -> list[str]:
    """Filled slots of the old template that the new one has no place for, and that the answer
    did not carry over into a slot of the same kind (a list into a list, a photo into a photo)."""
    old = {slot["name"]: slot["kind"] for slot in compile_layout(current.source).slots}
    new = {slot["name"]: slot["kind"] for slot in compile_layout(layout.source).slots}
    values = (section.get("content") or {}).get("values") or {}
    refilled = {new[name] for name, value in changed.items() if value is not None and name in new}
    return sorted(name for name, value in values.items()
                  if value not in (None, "", [], {}) and name not in new and old.get(name) not in refilled)


def _new(ref: str, item: dict[str, Any], refs: Refs) -> dict[str, Any]:
    layout = _layout(str(item.get("template") or ""), ref)
    variant = str(item.get("variant") or "") or layout.default_variant
    filled = _filled(_parse(item, ref), compile_layout(layout.source).slots, refs, f"{ref} ({template_name(layout)})")
    values = {name: value for name, value in filled.items() if value is not None}
    return _checked(f"sec_{uuid.uuid4().hex[:10]}", layout, variant, values, ref)


def _layout(template: str, ref: str) -> BuiltinLayout:
    layout = BUILTIN_LAYOUTS.get(f"slot_section.{template}")
    if layout is None:
        known = ", ".join(key.removeprefix("slot_section.") for key in BUILTIN_LAYOUTS)
        raise Refused(f"{ref}: there is no template {template!r}; use one of {known}")
    return layout


def _parse(item: dict[str, Any], ref: str) -> dict[str, Any]:
    try:
        values = json.loads(str(item.get("values_json") or "{}"))
    except json.JSONDecodeError as exc:
        raise Refused(f"{ref}: values_json is not valid JSON: {exc}") from exc
    if not isinstance(values, dict):
        raise Refused(f"{ref}: values_json is an object keyed by slot name")
    return values


def template_name(layout: BuiltinLayout) -> str:
    return layout.key.removeprefix("slot_section.")


def _filled(values: dict[str, Any], slots: list[dict[str, Any]], refs: Refs, where: str, previous: dict[str, Any] | None = None) -> dict[str, Any]:
    """Slot values from the answer; {"from": "<slot>"} takes that slot's content from the section as it was."""
    by_name = {slot["name"]: slot for slot in slots}
    unknown = sorted(set(values) - set(by_name))
    if unknown:
        raise Refused(f"{where}: no slot called {', '.join(unknown)}; its slots are {', '.join(by_name)}")
    filled: dict[str, Any] = {}
    for name, value in values.items():
        slot = by_name[name]
        if value is None:
            filled[name] = None
        elif isinstance(value, dict) and set(value) == {"from"}:
            if previous is None or value["from"] not in previous:
                raise Refused(f"{where} {name}: \"from\" names a slot of this section that has content; not {value['from']!r}")
            filled[name] = previous[value["from"]]
        elif slot["kind"] == "image":
            filled[name] = _image(value, refs, f"{where} {name}")
        elif slot["kind"] == "link":
            filled[name] = _link(value, refs, f"{where} {name}")
        elif slot["kind"] == "list" and isinstance(value, list):
            filled[name] = [_filled(entry if isinstance(entry, dict) else {}, slot["fields"], refs, where) for entry in value]
        else:
            filled[name] = value
    return filled


def _image(value: Any, refs: Refs, where: str) -> dict[str, Any]:
    image_id = str(value.get("image") or "") if isinstance(value, dict) else ""
    media = refs.images.get(image_id)
    if media is None:
        raise Refused(f'{where}: an image is {{"image": "<id from images>", "alt": "..."}}; no image {image_id!r}')
    alt = str(value.get("alt") or "").strip() or media.get("alt_text") or media.get("title") or "Photo"
    return {"source": "path", "path": media["file_path"], "thumb_path": media.get("thumb_path") or "",
            "alt": alt[:300], "shape": "natural"}


def _link(value: Any, refs: Refs, where: str) -> dict[str, Any]:
    if not isinstance(value, dict) or not str(value.get("label") or "").strip():
        raise Refused(f'{where}: a link is {{"label": "...", "href": "..."}}')
    href = str(value.get("href") or "").strip()
    if href.startswith("/") and not href.startswith("/media/"):
        page = href.split("#", 1)[0].rstrip("/") or "/"
        if page not in refs.pages and page.split("/")[1] not in refs.collections:
            raise Refused(f"{where}: {href} is not a page of the site")
    return {"label": str(value["label"]).strip(), "target_type": "external_url", "page_id": None, "href": href}


def _checked(section_id: str, layout: BuiltinLayout, variant: str, values: dict[str, Any], ref: str) -> dict[str, Any]:
    if variant not in {item.key for item in layout.variants}:
        looks = ", ".join(item.key for item in layout.variants)
        raise Refused(f"{ref}: {layout.key.removeprefix('slot_section.')} has no look {variant!r}; use one of {looks}")
    try:
        section = SlotSection.model_validate({"id": section_id, "type": "slot_section", "layout": layout.key,
                                              "settings": {"variant": variant}, "content": {"values": values}})
    except ValidationError as exc:
        raise Refused(f"{ref}: {exc.errors()[0]['msg'].removeprefix('Value error, ')}") from exc
    return section.model_dump(mode="json")


def _label(section: dict[str, Any]) -> str:
    layout = BUILTIN_LAYOUTS.get(str(section.get("layout") or ""))
    title = ((section.get("content") or {}).get("values") or {}).get("title")
    name = layout.label if layout else str(section.get("type") or "a section")
    return f"{name} “{title}”" if isinstance(title, str) and title else name
