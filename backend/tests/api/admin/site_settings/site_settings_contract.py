from __future__ import annotations

from typing import Any


EXPECTED_SITE_SETTINGS_KEYS = {
    "id",
    "site_name",
    "site_name_font",
    "logo_path",
    "primary_font",
    "theme",
    "default_seo_title",
    "default_seo_description",
    "updated_at",
}


def assert_site_settings_contract(site_settings: dict[str, Any]) -> None:
    missing = EXPECTED_SITE_SETTINGS_KEYS - set(site_settings.keys())
    assert not missing, f"Missing site settings keys: {missing}"

    for key in site_settings:
        assert key == key.lower(), f"Site settings key should be snake_case/lowercase: {key}"

    assert isinstance(site_settings["id"], int)
    assert isinstance(site_settings["site_name"], str)
    assert site_settings["site_name_font"] is None or isinstance(site_settings["site_name_font"], str)
    assert site_settings["logo_path"] is None or isinstance(site_settings["logo_path"], str)
    assert site_settings["primary_font"] is None or isinstance(site_settings["primary_font"], str)
    assert site_settings["theme"] is None or isinstance(site_settings["theme"], dict)
    assert site_settings["default_seo_title"] is None or isinstance(site_settings["default_seo_title"], str)
    assert site_settings["default_seo_description"] is None or isinstance(site_settings["default_seo_description"], str)
    assert isinstance(site_settings["updated_at"], str)


def assert_site_settings_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "site settings response data must be an object"
    assert_site_settings_contract(data)
    return data
