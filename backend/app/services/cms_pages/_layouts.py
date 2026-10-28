"""Who may change a slot section's layout.

A slot section's layout (its HTML and CSS) is written by FaberMax: an
operator now, the section builder agent later. Site owners and editors fill
its slots, the words and photos, and may move or delete the section, but
not add one with a new layout or change the layout of one they have.
"""
from __future__ import annotations

from typing import Any

from app.services.cms_pages.errors import layout_operator_only

SLOT_SECTION = "slot_section"


def _layouts(content: dict[str, Any] | None) -> dict[str, tuple[str, str]]:
    """Each slot section's (layout, CSS), by section id."""
    sections = (content or {}).get("sections") or []
    return {
        section["id"]: (str(section["content"].get("source", "")).strip(), str(section["content"].get("css", "")).strip())
        for section in sections
        if isinstance(section, dict) and section.get("type") == SLOT_SECTION and isinstance(section.get("content"), dict)
    }


def check_layout_changes(current: dict[str, Any] | None, new: dict[str, Any], *, may_edit_layouts: bool) -> None:
    """Refuse a new or changed slot section layout from someone who may not write layouts."""
    if may_edit_layouts:
        return
    before = _layouts(current)
    for section_id, layout in _layouts(new).items():
        if before.get(section_id) != layout:
            raise layout_operator_only()
