from __future__ import annotations

from typing import Any

HEADER_NAV_KEYS = {
    "id",
    "layout_preset",
    "sticky",
    "header_height",
    "background_color",
    "content_width",
    "text_direction",
    "show_site_name_with_logo",
    "brand_font_size",
    "brand_font_weight",
    "brand_letter_spacing",
    "brand_font_color",
    "brand_gap",
    "brand_max_logo_height",
    "nav_font_family",
    "nav_font_size",
    "nav_font_weight",
    "nav_text_transform",
    "nav_letter_spacing",
    "link_spacing",
    "nav_font_color",
    "nav_hover_color",
    "show_bottom_border",
    "border_color",
    "border_thickness",
    "updated_at",
}
HEADER_NAV_BOOL_KEYS = {"sticky", "show_site_name_with_logo", "show_bottom_border"}
HEADER_NAV_STR_KEYS = {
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
    "updated_at",
}
HEADER_NAV_OPTIONAL_STR_KEYS = {
    "background_color",
    "brand_font_color",
    "nav_font_family",
    "nav_font_color",
    "nav_hover_color",
    "border_color",
}


def assert_header_nav_contract(header_nav: Any) -> None:
    """Effective header nav values, as returned by the public endpoint."""
    assert isinstance(header_nav, dict), "header nav must be an object"
    _assert_header_nav_fields(header_nav)


def assert_admin_header_nav_contract(header_nav: Any) -> None:
    """Own header nav values plus the separate inherited theme block (admin endpoints)."""
    assert isinstance(header_nav, dict), "header nav must be an object"
    fields = {key: value for key, value in header_nav.items() if key != "inherited"}
    _assert_header_nav_fields(fields)

    inherited = header_nav.get("inherited")
    assert isinstance(inherited, dict), "admin header nav must include an inherited object"
    assert set(inherited.keys()) == HEADER_NAV_OPTIONAL_STR_KEYS, (
        f"inherited keys mismatch: {set(inherited.keys())}"
    )
    for key, value in inherited.items():
        assert value is None or isinstance(value, str), f"inherited.{key} must be a string or null"


def _assert_header_nav_fields(header_nav: dict[str, Any]) -> None:
    assert set(header_nav.keys()) == HEADER_NAV_KEYS, (
        f"header nav keys mismatch: missing {HEADER_NAV_KEYS - set(header_nav)}, "
        f"extra {set(header_nav) - HEADER_NAV_KEYS}"
    )

    assert isinstance(header_nav["id"], int)
    for key in HEADER_NAV_BOOL_KEYS:
        assert isinstance(header_nav[key], bool), f"{key} must be a bool"
    for key in HEADER_NAV_STR_KEYS:
        assert isinstance(header_nav[key], str), f"{key} must be a string"
    for key in HEADER_NAV_OPTIONAL_STR_KEYS:
        assert header_nav[key] is None or isinstance(header_nav[key], str), (
            f"{key} must be a string or null"
        )
