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
    assert theme.get("colors") is None or isinstance(theme.get("colors"), dict)
    assert theme.get("layout") is None or isinstance(theme.get("layout"), dict)
    assert theme.get("radius") is None or isinstance(theme.get("radius"), dict)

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
    for section in ("identity", "brand", "theme", "seo_defaults"):
        assert site_config[section] == expected_payload[section], (
            f"Expected {section} to match updated site config payload"
        )
