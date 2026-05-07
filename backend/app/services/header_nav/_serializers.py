from __future__ import annotations

from typing import Any

from app.models.header_nav import HeaderNavSettings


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

