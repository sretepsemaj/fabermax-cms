from __future__ import annotations

from typing import Any

FOOTER_KEYS = {
    "id",
    "enabled",
    "layout_preset",
    "content_width",
    "background_color",
    "text_color",
    "text_direction",
    "show_logo",
    "show_site_name",
    "brand_layout",
    "logo_max_height",
    "show_page_links",
    "show_custom_links",
    "link_layout",
    "show_tagline",
    "show_social_links",
    "show_copyright",
    "show_top_border",
    "border_color",
    "border_thickness",
    "content_json",
    "updated_at",
}
FOOTER_BOOL_KEYS = {
    "enabled",
    "show_logo",
    "show_site_name",
    "show_page_links",
    "show_custom_links",
    "show_tagline",
    "show_social_links",
    "show_copyright",
    "show_top_border",
}
FOOTER_STR_KEYS = {
    "layout_preset",
    "content_width",
    "text_direction",
    "brand_layout",
    "logo_max_height",
    "link_layout",
    "border_thickness",
    "updated_at",
}
FOOTER_OPTIONAL_STR_KEYS = {"background_color", "text_color", "border_color"}

CONTENT_KEYS = {"tagline", "custom_links", "social_links", "copyright"}
CUSTOM_LINK_KEYS = {"id", "label", "href", "target"}
SOCIAL_LINK_KEYS = {"id", "platform", "label", "href"}
COPYRIGHT_KEYS = {"mode", "text"}


def assert_footer_contract(footer: Any) -> None:
    """A footer object as returned by the admin and public footer endpoints."""
    assert isinstance(footer, dict), "footer must be an object"
    assert set(footer.keys()) == FOOTER_KEYS, (
        f"footer keys mismatch: missing {FOOTER_KEYS - set(footer)}, "
        f"extra {set(footer) - FOOTER_KEYS}"
    )

    assert isinstance(footer["id"], int)
    for key in FOOTER_BOOL_KEYS:
        assert isinstance(footer[key], bool), f"{key} must be a bool"
    for key in FOOTER_STR_KEYS:
        assert isinstance(footer[key], str), f"{key} must be a string"
    for key in FOOTER_OPTIONAL_STR_KEYS:
        assert footer[key] is None or isinstance(footer[key], str), (
            f"{key} must be a string or null"
        )

    assert_footer_content_contract(footer["content_json"])


def assert_footer_content_contract(content: Any) -> None:
    assert isinstance(content, dict), "footer content_json must be an object"
    assert set(content.keys()) == CONTENT_KEYS, (
        f"content_json keys mismatch: {set(content.keys())}"
    )

    assert isinstance(content["tagline"], str)

    assert isinstance(content["custom_links"], list)
    for link in content["custom_links"]:
        _assert_str_object(link, CUSTOM_LINK_KEYS, "custom link")

    assert isinstance(content["social_links"], list)
    for link in content["social_links"]:
        _assert_str_object(link, SOCIAL_LINK_KEYS, "social link")

    _assert_str_object(content["copyright"], COPYRIGHT_KEYS, "copyright")


def _assert_str_object(value: Any, keys: set[str], name: str) -> None:
    assert isinstance(value, dict), f"{name} must be an object"
    assert set(value.keys()) == keys, f"{name} keys mismatch: {set(value.keys())}"
    for key in keys:
        assert isinstance(value[key], str), f"{name}.{key} must be a string"
