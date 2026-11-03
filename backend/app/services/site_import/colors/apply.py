"""Putting an old site's palette on a site that wears a design family."""
from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.cms.design_families import DesignFamily
from app.schemas.site_config import PALETTE_COLOR_KEYS, SiteConfigUpdate
from app.services.site_config.commands import update_site_config
from app.services.site_import.colors.palette import theme_colors

_ROLE_NAMES = {
    "background": "page", "text": "words", "heading": "headings", "link": "links", "link_hover": "links pointed at",
    "button": "buttons", "header": "header", "footer": "footer", "theme_color": "browser bar",
    "sqs_white": "Squarespace white", "sqs_black": "Squarespace black", "sqs_accent": "Squarespace accent",
    "sqs_light_accent": "Squarespace light accent", "sqs_dark_accent": "Squarespace dark accent",
}
_PALETTE_NAMES = {
    "background": "Background", "surface": "Surface", "text": "Text", "soft_text": "Soft text",
    "brand": "Brand", "accent": "Accent", "dark": "Dark",
}


def dress_in_old_colors_db(db: Session, palette: dict[str, Any], family: DesignFamily) -> None:
    """Sets the palette, and the header and footer to match. Does not commit: it
    belongs to the import's transaction, after the family's design is staged."""
    update_site_config(db, SiteConfigUpdate.model_validate({"theme": {"colors": theme_colors(palette, family)}}), commit=False)


def old_colors_lines(found: dict[str, str], palette: dict[str, Any] | None) -> list[str]:
    if not found:
        return ["", "Old site colors: none found; the design's own colors stay."]
    lines = ["", "Old site colors:"]
    lines += [f"  {_ROLE_NAMES.get(role, role):<26} {color}" for role, color in found.items()]
    if palette is None:
        return [*lines, "  They do not make a readable palette; the design's own colors stay."]
    lines.append("Their palette, on the design:")
    lines += [f"  {_PALETTE_NAMES[key]:<26} {palette[key]}" for key in PALETTE_COLOR_KEYS]
    return lines
