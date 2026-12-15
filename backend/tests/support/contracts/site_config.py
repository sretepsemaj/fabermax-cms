from __future__ import annotations

from typing import Any

SITE_CONFIG_KEYS = {"id", "identity", "theme", "seo_defaults", "updated_at"}
IDENTITY_KEYS = {
    "look",
    "page_design",
    "tagline",
    "site_name",
    "logo_path",
    "logo_media_key",
    "logo_thumb_path",
    "logo_alt_text",
}
# Sent on write; logo_path and logo_thumb_path are read-only.
WRITABLE_IDENTITY_KEYS = {"site_name", "logo_media_key", "logo_alt_text", "page_design", "tagline", "look"}
THEME_KEYS = {"preset_key", "fonts", "colors", "layout", "radius", "scale"}
FONT_KEYS = {"primary", "brand", "nav", "heading"}
COLOR_SURFACE_KEYS = {
    "page": {"bg", "panel", "text", "text_muted", "border"},
    "header": {"bg", "text", "border", "accent"},
    "footer": {"bg", "text", "border"},
    "button": {"bg", "bg_hover", "text", "text_hover"},
}
PALETTE_KEYS = {
    "background", "surface", "text", "soft_text", "brand", "accent", "dark", "source", "ready_key", "worked_out",
}
PALETTE_SOURCES = {"site_colors", "human", "ready", "orion"}
WORKED_OUT_KEYS = {"brand_hover", "accent_hover", "on_brand", "on_accent", "on_dark", "border", "soft_tint"}
LAYOUT_KEYS = {"container_width", "content_width"}
RADIUS_KEYS = {"card", "button", "input"}
SCALE_CHOICES = {
    "text_size": {"smaller", "standard", "larger"},
    "contrast": {"subtle", "balanced", "dramatic"},
    "spacing": {"compact", "comfortable", "airy"},
    "motion": {"none", "subtle", "lively"},
    "pictures": {"whole", "filled"},
}
SEO_DEFAULTS_KEYS = {"title", "description"}


def assert_site_config_contract(site_config: Any) -> None:
    """A site config object as returned by the admin and public site config endpoints."""
    assert isinstance(site_config, dict), "site config must be an object"
    assert set(site_config.keys()) == SITE_CONFIG_KEYS, (
        f"site config keys mismatch: missing {SITE_CONFIG_KEYS - set(site_config)}, "
        f"extra {set(site_config) - SITE_CONFIG_KEYS}"
    )
    assert isinstance(site_config["id"], int)
    assert isinstance(site_config["updated_at"], str)

    identity = site_config["identity"]
    _assert_optional_str_object(identity, IDENTITY_KEYS, "identity")
    assert isinstance(identity["site_name"], str), "identity.site_name must be a string"

    assert_site_theme_contract(site_config["theme"])
    _assert_optional_str_object(site_config["seo_defaults"], SEO_DEFAULTS_KEYS, "seo_defaults")


def assert_site_theme_contract(theme: Any) -> None:
    assert isinstance(theme, dict), "theme must be an object"
    assert set(theme.keys()) == THEME_KEYS, f"theme keys mismatch: {set(theme.keys())}"
    _assert_optional_str(theme["preset_key"], "theme.preset_key")
    _assert_optional_str_object(theme["fonts"], FONT_KEYS, "theme.fonts")
    _assert_optional_str_object(theme["layout"], LAYOUT_KEYS, "theme.layout")
    _assert_optional_str_object(theme["radius"], RADIUS_KEYS, "theme.radius")
    scale = theme["scale"]
    assert isinstance(scale, dict) and set(scale) == set(SCALE_CHOICES), "theme.scale keys mismatch"
    for key, choices in SCALE_CHOICES.items():
        assert scale[key] in choices, f"theme.scale.{key} must be one of its choices"

    colors = theme["colors"]
    assert isinstance(colors, dict), "theme.colors must be an object"
    expected_color_keys = set(COLOR_SURFACE_KEYS) | {"palette"}
    assert set(colors.keys()) == expected_color_keys, (
        f"theme.colors keys mismatch: missing {expected_color_keys - set(colors)}, "
        f"extra {set(colors) - expected_color_keys}"
    )
    for surface, keys in COLOR_SURFACE_KEYS.items():
        _assert_optional_str_object(colors[surface], keys, f"theme.colors.{surface}")
    assert_palette_contract(colors["palette"])


def assert_palette_contract(palette: Any) -> None:
    """The seven named colors, where they came from, and the colors worked out from them."""
    assert isinstance(palette, dict), "theme.colors.palette must be an object"
    assert set(palette) == PALETTE_KEYS, f"theme.colors.palette keys mismatch: {set(palette)}"
    assert palette["source"] in PALETTE_SOURCES, "theme.colors.palette.source must be one of its choices"
    worked_out = palette["worked_out"]
    if worked_out is not None:
        assert set(worked_out) == WORKED_OUT_KEYS, f"palette.worked_out keys mismatch: {set(worked_out)}"
        assert all(isinstance(value, str) for value in worked_out.values()), "palette.worked_out values are strings"


def assert_site_config_matches_update(
    site_config: dict[str, Any],
    payload: dict[str, Any],
) -> None:
    """Every value sent in a full PUT body comes back unchanged."""
    identity = {key: site_config["identity"][key] for key in WRITABLE_IDENTITY_KEYS}
    assert identity == payload["identity"]
    assert site_config["seo_defaults"] == payload["seo_defaults"]

    theme = site_config["theme"]
    expected_theme = payload["theme"]
    for key in ("preset_key", "fonts", "layout", "radius"):
        assert theme[key] == expected_theme[key], f"theme.{key}"
    for surface in COLOR_SURFACE_KEYS:
        assert theme["colors"][surface] == expected_theme["colors"][surface], (
            f"theme.colors.{surface}"
        )


def _assert_optional_str(value: Any, label: str) -> None:
    assert value is None or isinstance(value, str), f"{label} must be a string or null"


def _assert_optional_str_object(value: Any, keys: set[str], label: str) -> None:
    assert isinstance(value, dict), f"{label} must be an object"
    assert set(value.keys()) == keys, f"{label} keys mismatch: {set(value.keys())}"
    for key in keys:
        _assert_optional_str(value[key], f"{label}.{key}")
