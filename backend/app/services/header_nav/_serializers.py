from __future__ import annotations

from typing import Any

from app.models.header_nav import HeaderNavSettings
from app.schemas.site_config import SiteConfigRead


def serialize_header_nav(settings: HeaderNavSettings) -> dict[str, Any]:
    return {
        "id": settings.id,
        "layout_preset": settings.layout_preset,
        "sticky": settings.sticky,
        "header_height": settings.header_height,
        "background_color": settings.background_color,
        "content_width": settings.content_width,
        "text_direction": settings.text_direction,
        "show_site_name_with_logo": settings.show_site_name_with_logo,
        "brand_font_size": settings.brand_font_size,
        "brand_font_weight": settings.brand_font_weight,
        "brand_letter_spacing": settings.brand_letter_spacing,
        "brand_font_color": settings.brand_font_color,
        "brand_gap": settings.brand_gap,
        "brand_max_logo_height": settings.brand_max_logo_height,
        "nav_font_family": settings.nav_font_family,
        "nav_font_size": settings.nav_font_size,
        "nav_font_weight": settings.nav_font_weight,
        "nav_text_transform": settings.nav_text_transform,
        "nav_letter_spacing": settings.nav_letter_spacing,
        "link_spacing": settings.link_spacing,
        "nav_font_color": settings.nav_font_color,
        "nav_hover_color": settings.nav_hover_color,
        "show_bottom_border": settings.show_bottom_border,
        "border_color": settings.border_color,
        "border_thickness": settings.border_thickness,
        "updated_at": settings.updated_at,
    }


def _non_empty_string(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    normalized = value.strip()
    return normalized or None


def serialize_header_nav_with_site_defaults(
    settings: HeaderNavSettings,
    site_config: SiteConfigRead,
) -> dict[str, Any]:
    payload = serialize_header_nav(settings)

    theme = site_config.theme
    theme_fonts = theme.fonts
    theme_colors = theme.colors
    header_colors = theme_colors.header if theme_colors else None

    primary_font = _non_empty_string(theme_fonts.primary if theme_fonts else None) or _non_empty_string(theme.primary_font)
    nav_font = _non_empty_string(theme_fonts.nav if theme_fonts else None) or primary_font
    header_bg = _non_empty_string(header_colors.bg if header_colors else None)
    header_text = _non_empty_string(header_colors.text if header_colors else None)
    header_border = _non_empty_string(header_colors.border if header_colors else None)

    payload["background_color"] = _non_empty_string(payload.get("background_color")) or header_bg
    payload["nav_font_family"] = _non_empty_string(payload.get("nav_font_family")) or nav_font
    payload["nav_font_color"] = _non_empty_string(payload.get("nav_font_color")) or header_text
    payload["brand_font_color"] = _non_empty_string(payload.get("brand_font_color")) or header_text
    payload["nav_hover_color"] = _non_empty_string(payload.get("nav_hover_color")) or header_text
    payload["border_color"] = _non_empty_string(payload.get("border_color")) or header_border

    return payload
