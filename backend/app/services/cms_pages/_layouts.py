"""Who may change a slot section's layout.

A slot section's layout (its HTML and CSS) is written by FaberMax: an
operator now, the section builder agent later. Site owners and editors fill
its slots, the words and photos, may move or delete the section, and may
use any built-in layout (app/cms/slot_layouts/builtin.py), whose HTML and
CSS the server fills in. They may not add a custom layout or change one.
"""
from __future__ import annotations

from typing import Any

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.services.cms_pages.errors import layout_operator_only

SLOT_SECTION = "slot_section"


def _custom_layouts(content: dict[str, Any] | None) -> dict[str, tuple[str, str]]:
    """Each custom slot section's (HTML, CSS), by section id; built-in layouts are left out."""
    sections = (content or {}).get("sections") or []
    return {
        section["id"]: (str(section["content"].get("source", "")).strip(), str(section["content"].get("css", "")).strip())
        for section in sections
        if isinstance(section, dict) and section.get("type") == SLOT_SECTION
        and section.get("layout") not in BUILTIN_LAYOUTS and isinstance(section.get("content"), dict)
    }


def check_layout_changes(current: dict[str, Any] | None, new: dict[str, Any], *, may_edit_layouts: bool) -> None:
    """Refuse a new or changed slot section layout from someone who may not write layouts."""
    if may_edit_layouts:
        return
    before = _custom_layouts(current)
    for section_id, layout in _custom_layouts(new).items():
        if before.get(section_id) != layout:
            raise layout_operator_only()
