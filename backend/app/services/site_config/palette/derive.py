"""Palettes worked out from other colors: an old site's colors read as a palette,
and the colors every palette gives (hover shades, words on each color, borders)."""
from __future__ import annotations

from typing import Any

from app.schemas.site_config import PALETTE_COLOR_KEYS
from app.services.site_config.palette.contrast import (
    contrast,
    luminance,
    mix,
    normalize_hex,
)

# Words on a color must read at least this well (WCAG AA for body text).
READABLE = 4.5


def palette_from_site_colors(colors: dict[str, Any]) -> dict[str, Any]:
    """A site without a stored palette: its page, button and footer colors read as
    the seven, so nothing it shows changes. Accent starts as Brand."""
    page = colors.get("page") or {}
    button = colors.get("button") or {}
    footer = colors.get("footer") or {}
    return {
        "background": page.get("bg"),
        "surface": page.get("panel"),
        "text": page.get("text"),
        "soft_text": page.get("text_muted"),
        "brand": button.get("bg"),
        "accent": button.get("bg"),
        "dark": footer.get("bg"),
        "source": "site_colors",
        "ready_key": None,
    }


def _hover(color: str) -> str:
    # Darker on hover; a color that is nearly black gets lighter instead.
    return mix(color, "#ffffff", 0.85) if luminance(color) < 0.03 else mix(color, "#000000", 0.85)


def _words_on(color: str, background: str, text: str) -> str:
    """The palette's own Background or Text, whichever reads better on `color`;
    plain white or black when neither reads well enough."""
    best = max((background, text), key=lambda words: contrast(words, color))
    if contrast(best, color) >= READABLE:
        return best
    return max(("#ffffff", "#000000"), key=lambda words: contrast(words, color))


def worked_out_colors(palette: dict[str, Any]) -> dict[str, str] | None:
    """None when any of the seven is not a hex code."""
    hexes = {key: normalize_hex(palette.get(key)) for key in PALETTE_COLOR_KEYS}
    if any(value is None for value in hexes.values()):
        return None
    colors: dict[str, str] = {key: value for key, value in hexes.items() if value is not None}
    background, text = colors["background"], colors["text"]
    return {
        "brand_hover": _hover(colors["brand"]),
        "accent_hover": _hover(colors["accent"]),
        "on_brand": _words_on(colors["brand"], background, text),
        "on_accent": _words_on(colors["accent"], background, text),
        "on_dark": _words_on(colors["dark"], background, text),
        "border": mix(text, background, 0.15),
        # The same tint templates use as SOFT_TINT (cms/slot_layouts/template.py).
        "soft_tint": mix(text, background, 0.06),
    }


def site_colors_from_palette(palette: dict[str, Any]) -> dict[str, dict[str, str]]:
    """The page and button colors a stored palette gives, so everything that reads
    them today shows the palette. Header and footer keep their own colors (C4)."""
    worked_out = worked_out_colors(palette) or {}
    return {
        "page": {
            "bg": palette["background"],
            "panel": palette["surface"],
            "text": palette["text"],
            "text_muted": palette["soft_text"],
            "border": worked_out["border"],
        },
        "button": {
            "bg": palette["brand"],
            "bg_hover": worked_out["brand_hover"],
            "text": worked_out["on_brand"],
            "text_hover": worked_out["on_brand"],
        },
    }
