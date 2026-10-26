from __future__ import annotations

from typing import Any

# A valid PUT /header-nav body that differs from the defaults in every field.
HEADER_NAV_UPDATE: dict[str, Any] = {
    "layout_preset": "stacked-centered",
    "sticky": False,
    "header_height": "tall",
    "background_color": "#0f172a",
    "content_width": "wide",
    "text_direction": "rtl",
    "show_site_name_with_logo": True,
    "brand_font_size": "lg",
    "brand_font_weight": "bold",
    "brand_letter_spacing": "wide",
    "brand_font_color": "#f8fafc",
    "brand_gap": "wide",
    "brand_max_logo_height": "lg",
    "nav_font_family": "Oswald, sans-serif",
    "nav_font_size": "lg",
    "nav_font_weight": "medium",
    "nav_text_transform": "uppercase",
    "nav_letter_spacing": "wide",
    "link_spacing": "wide",
    "nav_font_color": "#e2e8f0",
    "nav_hover_color": "#38bdf8",
    "show_bottom_border": False,
    "border_color": "#334155",
    "border_thickness": "thick",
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

# Header fields that fall back to a site-config value when left blank,
# as (header field, path into site config `theme`).
HEADER_NAV_INHERITED_FIELDS = (
    ("background_color", ("colors", "header", "bg")),
    ("brand_font_color", ("colors", "header", "text")),
    ("nav_font_color", ("colors", "header", "text")),
    ("nav_hover_color", ("colors", "header", "text")),
    ("border_color", ("colors", "header", "border")),
    ("nav_font_family", ("fonts", "nav")),
)
