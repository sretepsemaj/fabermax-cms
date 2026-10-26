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


def inherited_header_values(site_config: SiteConfigRead) -> dict[str, str | None]:
    """Theme values for each header field that can be left empty to inherit."""
    theme = site_config.theme
    theme_fonts = theme.fonts
    theme_colors = theme.colors
    header_colors = theme_colors.header if theme_colors else None

    primary_font = _non_empty_string(theme_fonts.primary if theme_fonts else None) or _non_empty_string(theme.primary_font)
    nav_font = _non_empty_string(theme_fonts.nav if theme_fonts else None) or primary_font
    header_bg = _non_empty_string(header_colors.bg if header_colors else None)
    header_text = _non_empty_string(header_colors.text if header_colors else None)
    header_border = _non_empty_string(header_colors.border if header_colors else None)

    return {
        "background_color": header_bg,
        "brand_font_color": header_text,
        "nav_font_family": nav_font,
        "nav_font_color": header_text,
        "nav_hover_color": header_text,
        "border_color": header_border,
    }


def serialize_header_nav_with_site_defaults(
    settings: HeaderNavSettings,
    site_config: SiteConfigRead,
) -> dict[str, Any]:
    """Effective header values for rendering: own value, else the theme value."""
    payload = serialize_header_nav(settings)

    for key, inherited in inherited_header_values(site_config).items():
        payload[key] = _non_empty_string(payload.get(key)) or inherited

    return payload


def serialize_admin_header_nav(
    settings: HeaderNavSettings,
    site_config: SiteConfigRead,
) -> dict[str, Any]:
    """Own header values for editing, with theme fallbacks kept separate."""
    payload = serialize_header_nav(settings)

    for key in inherited_header_values(site_config):
        payload[key] = _non_empty_string(payload.get(key))

    payload["inherited"] = inherited_header_values(site_config)
    return payload
