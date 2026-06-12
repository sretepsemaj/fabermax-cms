from __future__ import annotations

from typing import Any


EXPECTED_SITE_CONFIG_KEYS = {
    "id",
    "identity",
    "brand",
    "theme",
    "seo_defaults",
    "updated_at",
}


def assert_optional_string(value: Any, label: str) -> None:
    assert value is None or isinstance(value, str), f"{label} must be a string or null"


def assert_object(value: Any, label: str) -> dict[str, Any]:
    assert isinstance(value, dict), f"{label} must be an object"
    return value


def assert_theme_fonts_contract(theme: dict[str, Any]) -> dict[str, Any]:
    fonts = assert_object(theme.get("fonts"), "theme.fonts")
    assert_optional_string(fonts.get("primary"), "theme.fonts.primary")
    assert_optional_string(fonts.get("brand"), "theme.fonts.brand")
    assert_optional_string(fonts.get("nav"), "theme.fonts.nav")
    return fonts


def assert_theme_colors_contract(theme: dict[str, Any]) -> dict[str, Any]:
    colors = assert_object(theme.get("colors"), "theme.colors")

    page = assert_object(colors.get("page"), "theme.colors.page")
    assert_optional_string(page.get("bg"), "theme.colors.page.bg")
    assert_optional_string(page.get("panel"), "theme.colors.page.panel")
    assert_optional_string(page.get("text"), "theme.colors.page.text")
    assert_optional_string(page.get("text_muted"), "theme.colors.page.text_muted")
    assert_optional_string(page.get("border"), "theme.colors.page.border")

    header = assert_object(colors.get("header"), "theme.colors.header")
    assert_optional_string(header.get("bg"), "theme.colors.header.bg")
    assert_optional_string(header.get("text"), "theme.colors.header.text")
    assert_optional_string(header.get("border"), "theme.colors.header.border")

    footer = assert_object(colors.get("footer"), "theme.colors.footer")
    assert_optional_string(footer.get("bg"), "theme.colors.footer.bg")
    assert_optional_string(footer.get("text"), "theme.colors.footer.text")
    assert_optional_string(footer.get("border"), "theme.colors.footer.border")

    button = assert_object(colors.get("button"), "theme.colors.button")
    assert_optional_string(button.get("bg"), "theme.colors.button.bg")
    assert_optional_string(button.get("bg_hover"), "theme.colors.button.bg_hover")
    assert_optional_string(button.get("text"), "theme.colors.button.text")
    assert_optional_string(button.get("text_hover"), "theme.colors.button.text_hover")

    return colors


def assert_theme_layout_contract(theme: dict[str, Any]) -> dict[str, Any]:
    layout = assert_object(theme.get("layout"), "theme.layout")
    assert_optional_string(layout.get("container_width"), "theme.layout.container_width")
    assert_optional_string(layout.get("content_width"), "theme.layout.content_width")
    return layout


def assert_theme_radius_contract(theme: dict[str, Any]) -> dict[str, Any]:
    radius = assert_object(theme.get("radius"), "theme.radius")
    assert_optional_string(radius.get("card"), "theme.radius.card")
    assert_optional_string(radius.get("button"), "theme.radius.button")
    assert_optional_string(radius.get("input"), "theme.radius.input")
    return radius


def assert_site_config_contract(site_config: dict[str, Any]) -> None:
    missing = EXPECTED_SITE_CONFIG_KEYS - set(site_config.keys())
    assert not missing, f"Missing site config keys: {missing}"

    assert isinstance(site_config["id"], int)
    assert isinstance(site_config["updated_at"], str)

    identity = assert_object(site_config["identity"], "identity")
    assert isinstance(identity.get("site_name"), str)
    assert_optional_string(identity.get("logo_path"), "identity.logo_path")
    assert_optional_string(identity.get("logo_alt_text"), "identity.logo_alt_text")

    brand = assert_object(site_config["brand"], "brand")
    assert_optional_string(brand.get("site_name_font"), "brand.site_name_font")

    theme = assert_object(site_config["theme"], "theme")
    assert_optional_string(theme.get("preset_key"), "theme.preset_key")
    assert_optional_string(theme.get("primary_font"), "theme.primary_font")
    assert_theme_fonts_contract(theme)
    assert_theme_colors_contract(theme)
    assert_theme_layout_contract(theme)
    assert_theme_radius_contract(theme)

    seo_defaults = assert_object(site_config["seo_defaults"], "seo_defaults")
    assert_optional_string(seo_defaults.get("title"), "seo_defaults.title")
    assert_optional_string(seo_defaults.get("description"), "seo_defaults.description")


def assert_site_config_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "site config response data must be an object"
    assert_site_config_contract(data)
    return data


def site_config_update_payload(site_config: dict[str, Any]) -> dict[str, Any]:
    return {
        "identity": site_config["identity"],
        "brand": site_config["brand"],
        "theme": site_config["theme"],
        "seo_defaults": site_config["seo_defaults"],
    }


def assert_site_config_matches_payload(
    site_config: dict[str, Any],
    expected_payload: dict[str, Any],
) -> None:
    assert site_config["identity"] == expected_payload["identity"], "Expected identity to match updated site config payload"
    assert site_config["brand"] == expected_payload["brand"], "Expected brand to match updated site config payload"
    assert site_config["seo_defaults"] == expected_payload["seo_defaults"], "Expected seo_defaults to match updated site config payload"

    actual_theme = assert_object(site_config["theme"], "theme")
    expected_theme = assert_object(expected_payload["theme"], "expected theme")

    assert actual_theme.get("preset_key") == expected_theme.get("preset_key"), "Expected theme.preset_key to match updated site config payload"
    assert actual_theme.get("fonts") == expected_theme.get("fonts"), "Expected theme.fonts to match updated site config payload"
    assert actual_theme.get("colors") == expected_theme.get("colors"), "Expected theme.colors to match updated site config payload"
    assert actual_theme.get("layout") == expected_theme.get("layout"), "Expected theme.layout to match updated site config payload"
    assert actual_theme.get("radius") == expected_theme.get("radius"), "Expected theme.radius to match updated site config payload"
