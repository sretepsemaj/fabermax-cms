from __future__ import annotations

from typing import Any

# A valid PUT /header-nav body that differs from the defaults in every field.
HEADER_NAV_UPDATE: dict[str, Any] = {
    "layout_preset": "stacked-centered",
    "sticky": False,
    "header_height": "tall",
    "content_width": "wide",
    "text_direction": "rtl",
    "show_site_name_with_logo": True,
    "brand_font_size": "lg",
    "brand_font_weight": "bold",
    "brand_letter_spacing": "wide",
    "brand_gap": "wide",
    "brand_max_logo_height": "lg",
    "nav_font_size": "lg",
    "nav_font_weight": "medium",
    "nav_text_transform": "uppercase",
    "nav_letter_spacing": "wide",
    "link_spacing": "wide",
    "show_bottom_border": False,
    "border_thickness": "thick",
    "extra_link_label": "Log in",
    "extra_link_href": "/login",
}

# Fields that accept only a fixed set of string values.
HEADER_NAV_ENUM_FIELDS = (
    "layout_preset",
    "header_height",
    "content_width",
    "text_direction",
    "brand_font_size",
    "brand_font_weight",
    "brand_letter_spacing",
    "brand_gap",
    "brand_max_logo_height",
    "nav_font_size",
    "nav_font_weight",
    "nav_text_transform",
    "nav_letter_spacing",
    "link_spacing",
    "border_thickness",
)

# Colour and font fields removed in favour of the site theme (owner decision 1).
HEADER_NAV_REMOVED_FIELDS = (
    "background_color",
    "brand_font_color",
    "nav_font_family",
    "nav_font_color",
    "nav_hover_color",
    "border_color",
)
