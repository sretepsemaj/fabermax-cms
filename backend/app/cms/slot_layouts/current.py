"""Stored slot sections, drawn with their built-in layout as FaberMax ships it now.

A section keeps a copy of its layout from when it was saved (its HTML, CSS,
compiled tree and scoped CSS). Reading it through here puts the current
built-in layout in place of that copy, so improving a template reaches every
page that uses it at once, without saving each page again. Only the design is
replaced: the section's values are its own, and a layout the library does not
hold (saving refuses one) is left exactly as stored.
"""
from __future__ import annotations

from functools import cache, lru_cache
from typing import Any

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.cms.slot_layouts.css import scoped_css
from app.cms.slot_layouts.headings import heading_tree
from app.cms.slot_layouts.html import CompiledLayout, compile_layout


def with_current_layouts(content: dict[str, Any]) -> dict[str, Any]:
    """Page content whose built-in slot sections carry the current layout; other sections as stored."""
    sections = content.get("sections")
    if not isinstance(sections, list):
        return content
    return {**content, "sections": [_current(section) for section in sections]}


def _current(section: Any) -> Any:
    if not isinstance(section, dict) or section.get("type") != "slot_section" or not isinstance(section.get("content"), dict):
        return section
    layout = BUILTIN_LAYOUTS.get(str(section.get("layout") or ""))
    if layout is None:
        return section
    compiled = _compiled(layout.key)
    settings = dict(section.get("settings") or {})
    # A look the template no longer has is drawn as its default look, as on save.
    if settings.get("variant") not in {variant.key for variant in layout.variants}:
        settings["variant"] = layout.default_variant
    return {
        **section,
        "settings": settings,
        "content": {
            **section["content"],
            "source": layout.source, "css": layout.css,
            "tree": heading_tree(compiled.tree, settings.get("heading_level")), "slots": compiled.slots,
            "scoped_css": _scoped(layout.key, str(section.get("id") or "")),
        },
    }


@cache
def _compiled(key: str) -> CompiledLayout:
    return compile_layout(BUILTIN_LAYOUTS[key].source)


@lru_cache(maxsize=4096)
def _scoped(key: str, section_id: str) -> str:
    return scoped_css(BUILTIN_LAYOUTS[key].css, f'[data-slot-section="{section_id}"]')
