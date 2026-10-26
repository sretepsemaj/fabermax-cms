from __future__ import annotations

from typing import Any

EXPECTED_HEADER_NAV_KEYS = {
    "id",
    "layout_preset",
    "sticky",
    "header_height",
    "content_width",
    "text_direction",
    "show_site_name_with_logo",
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
    "show_bottom_border",
    "border_thickness",
    "updated_at",
}


def assert_header_nav_contract(header_nav: dict[str, Any]) -> None:
    missing = EXPECTED_HEADER_NAV_KEYS - set(header_nav.keys())
    assert not missing, f"Missing header nav keys: {missing}"

    for key in header_nav:
        assert key == key.lower(), f"Header nav key should be snake_case/lowercase: {key}"

    assert isinstance(header_nav["id"], int)
    assert isinstance(header_nav["layout_preset"], str)
    assert isinstance(header_nav["sticky"], bool)
    assert isinstance(header_nav["header_height"], str)
    assert isinstance(header_nav["content_width"], str)
    assert isinstance(header_nav["text_direction"], str)
    assert isinstance(header_nav["show_site_name_with_logo"], bool)
    assert isinstance(header_nav["brand_font_size"], str)
    assert isinstance(header_nav["brand_font_weight"], str)
    assert isinstance(header_nav["brand_letter_spacing"], str)
    assert isinstance(header_nav["brand_gap"], str)
    assert isinstance(header_nav["brand_max_logo_height"], str)
    assert isinstance(header_nav["nav_font_size"], str)
    assert isinstance(header_nav["nav_font_weight"], str)
    assert isinstance(header_nav["nav_text_transform"], str)
    assert isinstance(header_nav["nav_letter_spacing"], str)
    assert isinstance(header_nav["link_spacing"], str)
    assert isinstance(header_nav["show_bottom_border"], bool)
    assert isinstance(header_nav["border_thickness"], str)
    assert isinstance(header_nav["updated_at"], str)


def assert_header_nav_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "header nav response data must be an object"
    assert_header_nav_contract(data)
    return data
