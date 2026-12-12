"""Count story pictures, independently of site and template policy."""

from typing import Any


def count_picture_sections(content: dict[str, Any] | None) -> int:
    """Count parts; mirrors frontend/src/designs/picture-first/sections.ts.

    Contact photos are text-section content, not story pictures. Validation
    belongs to the page schemas; this also tolerates incomplete legacy rows.
    """
    total = 0
    sections = (content or {}).get("sections")
    if not isinstance(sections, list):
        return 0
    for section in sections:
        if not isinstance(section, dict):
            continue
        kind, layout = section.get("type"), section.get("layout")
        values = section.get("content") or {}
        if not isinstance(values, dict):
            continue
        if kind == "slot_section":
            values = values.get("values") or {}
            if not isinstance(values, dict):
                continue
            if layout == "slot_section.picture_scenes":
                parts = values.get("sections")
                total += len(parts) if isinstance(parts, list) else 0
            elif layout == "slot_section.feature_split" and values.get("photo"):
                total += 1
        elif (
            (kind == "image_link_text" and layout in {"image_link_text.image_left", "image_link_text.image_right"})
            or (kind == "content_hero" and layout in {"content_hero.centered", "content_hero.image_right"})
        ) and values.get("image"):
            total += 1
    return total
