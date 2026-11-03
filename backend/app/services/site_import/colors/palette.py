"""An old site's colors as the seven-color palette, worn by a design family.

The family keeps its clothes (fonts, header, footer, layouts); the colors are
the business's own. Every color the old site does not show comes from the
family, and words are always made readable, whatever the old site did.
"""
from __future__ import annotations

from typing import Any

from app.cms.design_families import DesignFamily
from app.schemas.site_config import PALETTE_COLOR_KEYS
from app.services.site_config.palette import (
    palette_from_site_colors,
    palette_problems,
    worked_out_colors,
)
from app.services.site_config.palette.contrast import contrast, luminance, mix
from app.services.site_config.palette.derive import READABLE
from app.services.site_import.colors.css import is_colorful

# How different from the page a Brand or Accent must look to be seen at all.
_VISIBLE = 1.4
# A footer or color this dark can be the palette's Dark.
_DARK_LUMINANCE = 0.08


def family_palette(family: DesignFamily) -> dict[str, str]:
    colors = family.theme.colors.model_dump() if family.theme.colors else {}
    palette = palette_from_site_colors(colors)
    return {key: str(palette[key]) for key in PALETTE_COLOR_KEYS}


def palette_from_old_site(found: dict[str, str], family: DesignFamily) -> dict[str, Any] | None:
    """The seven colors, source "old_site"; None when the old site shows none of
    its own (then the family's colors stay)."""
    own = found
    if not own:
        return None
    base = family_palette(family)
    background = own.get("sqs_white") or own.get("background") or base["background"]
    text = _text(own, background, base["text"])
    brand = _first_visible(
        [own.get("button"), own.get("sqs_accent"), own.get("theme_color"), _colorful(own.get("link"))], background,
    ) or base["brand"]
    accent = _first_visible(
        [_colorful(own.get(role)) for role in ("sqs_accent", "link_hover", "link", "heading", "button", "theme_color")],
        background, unlike=brand,
    ) or brand
    palette: dict[str, Any] = {
        "background": background,
        "surface": _surface(own.get("sqs_light_accent"), text, background),
        "text": text,
        "soft_text": readable(mix(text, background, 0.72), background),
        "brand": brand,
        "accent": accent,
        "dark": _dark(own, text, background) or base["dark"],
        "source": "old_site",
        "ready_key": None,
    }
    return None if palette_problems(palette) else palette


def readable(color: str, ground: str) -> str:
    """`color`, or the nearest shade of it that reads on `ground`."""
    if contrast(color, ground) >= READABLE:
        return color
    target = "#000000" if contrast("#000000", ground) >= contrast("#ffffff", ground) else "#ffffff"
    for step in range(1, 21):
        shade = mix(target, color, step / 20)
        if contrast(shade, ground) >= READABLE:
            return shade
    return target


def _text(own: dict[str, str], background: str, fallback: str) -> str:
    """The words' color: the first that reads on the page, else the nearest
    readable shade of the first one there is."""
    candidates = [own.get(role) for role in ("sqs_black", "text", "heading")]
    present = [color for color in candidates if color is not None]
    for color in present:
        if contrast(color, background) >= READABLE:
            return color
    return readable(present[0] if present else fallback, background)


def _colorful(color: str | None) -> str | None:
    return color if color is not None and is_colorful(color) else None


def _first_visible(candidates: list[str | None], background: str, *, unlike: str | None = None) -> str | None:
    for color in candidates:
        if color is None or contrast(color, background) < _VISIBLE:
            continue
        if unlike is not None and contrast(color, unlike) < 1.2:
            continue
        return color
    return None


def _surface(light_accent: str | None, text: str, background: str) -> str:
    if light_accent is not None and contrast(text, light_accent) >= READABLE:
        return light_accent
    return mix(text, background, 0.04)


def _dark(own: dict[str, str], text: str, background: str) -> str | None:
    for color in (own.get("footer"), own.get("sqs_dark_accent"), own.get("button"), text):
        if color is not None and luminance(color) <= _DARK_LUMINANCE and contrast(color, background) >= 3:
            return color
    return None


def theme_colors(palette: dict[str, Any], family: DesignFamily) -> dict[str, Any]:
    """The palette plus header and footer colors in the family's pattern: a part the
    family paints like the page gets the page's colors, a darker one gets Dark."""
    worked = worked_out_colors(palette) or {}
    colors = family.theme.colors
    page_bg = colors.page.bg if colors and colors.page else None

    def part(bg: str | None) -> dict[str, str]:
        if bg is not None and page_bg is not None and bg.lower() != page_bg.lower():
            return {"bg": palette["dark"], "text": worked["on_dark"], "border": mix(worked["on_dark"], palette["dark"], 0.2)}
        return {"bg": palette["background"], "text": palette["text"], "border": worked["border"]}

    return {
        "palette": palette,
        "header": part(colors.header.bg if colors and colors.header else None),
        "footer": part(colors.footer.bg if colors and colors.footer else None),
    }
