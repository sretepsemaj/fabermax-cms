from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.header_nav import assert_admin_header_nav_contract
from tests.support.payloads.header_nav import (
    HEADER_NAV_ENUM_FIELDS,
    HEADER_NAV_INHERITED_FIELDS,
    HEADER_NAV_UPDATE,
)

URL = "/api/admin/v1/header-nav"
RESOURCE = "admin.header_nav"
SITE_CONFIG_URL = "/api/admin/v2/site-config"


def _get_header_nav(client: TestClient) -> dict[str, Any]:
    return assert_api_success(client.get(URL), resource=RESOURCE, action="get")["data"]


def _get_site_theme(client: TestClient) -> dict[str, Any]:
    res = client.get(SITE_CONFIG_URL)
    return assert_api_success(res, resource="admin.site_config", action="get")["data"]["theme"]


def _theme_value(theme: dict[str, Any], path: tuple[str, ...]) -> Any:
    value: Any = theme
    for key in path:
        value = value[key]
    return value


def _blank_inherited_fields() -> dict[str, Any]:
    return {**HEADER_NAV_UPDATE, **{field: None for field, _ in HEADER_NAV_INHERITED_FIELDS}}


def test_get_header_nav_requires_admin(client: TestClient) -> None:
    res = client.get(URL)

    assert_api_error(
        res,
        resource="admin.auth",
        action="get",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )


def test_put_header_nav_requires_admin(client: TestClient) -> None:
    res = client.put(URL, json=HEADER_NAV_UPDATE)

    assert_api_error(
        res,
        resource="admin.auth",
        action="get",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )


def test_get_header_nav_returns_defaults_on_fresh_install(admin_client: TestClient) -> None:
    res = admin_client.get(URL)

    header_nav = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert_admin_header_nav_contract(header_nav)
    assert header_nav["layout_preset"] == "logo-site-inline-split"
    assert header_nav["sticky"] is True
    assert header_nav["border_thickness"] == "thin"


def test_put_header_nav_returns_updated_values(admin_client: TestClient) -> None:
    res = admin_client.put(URL, json=HEADER_NAV_UPDATE)

    header_nav = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert_admin_header_nav_contract(header_nav)
    for key, expected in HEADER_NAV_UPDATE.items():
        assert header_nav[key] == expected, key


def test_put_header_nav_persists(admin_client: TestClient) -> None:
    admin_client.put(URL, json=HEADER_NAV_UPDATE)

    header_nav = _get_header_nav(admin_client)

    for key, expected in HEADER_NAV_UPDATE.items():
        assert header_nav[key] == expected, key


@pytest.mark.parametrize(("field", "theme_path"), HEADER_NAV_INHERITED_FIELDS)
def test_get_header_nav_keeps_blank_field_empty_and_reports_inherited_value(
    admin_client: TestClient,
    field: str,
    theme_path: tuple[str, ...],
) -> None:
    admin_client.put(URL, json=_blank_inherited_fields())

    header_nav = _get_header_nav(admin_client)

    expected = _theme_value(_get_site_theme(admin_client), theme_path)
    assert expected is not None
    assert header_nav[field] is None
    assert header_nav["inherited"][field] == expected


def test_put_header_nav_treats_whitespace_color_as_blank(admin_client: TestClient) -> None:
    admin_client.put(URL, json={**HEADER_NAV_UPDATE, "background_color": "   "})

    header_nav = _get_header_nav(admin_client)

    theme = _get_site_theme(admin_client)
    assert header_nav["background_color"] is None
    assert header_nav["inherited"]["background_color"] == theme["colors"]["header"]["bg"]


def test_get_header_nav_inherited_values_follow_site_config(admin_client: TestClient) -> None:
    admin_client.put(URL, json=_blank_inherited_fields())
    admin_client.patch(
        SITE_CONFIG_URL,
        json={"theme": {"colors": {"header": {"bg": "#123456", "text": "#abcdef", "border": "#654321"}}}},
    )

    inherited = _get_header_nav(admin_client)["inherited"]

    assert inherited["background_color"] == "#123456"
    assert inherited["nav_font_color"] == "#abcdef"
    assert inherited["border_color"] == "#654321"


def test_get_header_nav_inherits_primary_font_without_nav_font(
    admin_client: TestClient,
) -> None:
    admin_client.put(URL, json=_blank_inherited_fields())
    admin_client.patch(
        SITE_CONFIG_URL,
        json={"theme": {"fonts": {"primary": "Inter, sans-serif", "nav": ""}}},
    )

    header_nav = _get_header_nav(admin_client)

    assert header_nav["nav_font_family"] is None
    assert header_nav["inherited"]["nav_font_family"] == "Inter, sans-serif"


def test_get_header_nav_keeps_local_values_over_site_config(admin_client: TestClient) -> None:
    admin_client.put(URL, json=HEADER_NAV_UPDATE)
    admin_client.patch(
        SITE_CONFIG_URL,
        json={"theme": {"colors": {"header": {"bg": "#123456", "text": "#abcdef", "border": "#654321"}}}},
    )

    header_nav = _get_header_nav(admin_client)

    for field, _ in HEADER_NAV_INHERITED_FIELDS:
        assert header_nav[field] == HEADER_NAV_UPDATE[field], field


def test_saving_header_unchanged_keeps_site_config_inheritance(
    admin_client: TestClient,
) -> None:
    admin_client.put(URL, json=_blank_inherited_fields())
    current = _get_header_nav(admin_client)
    payload = {
        key: value for key, value in current.items() if key not in {"id", "updated_at", "inherited"}
    }
    admin_client.put(URL, json=payload)

    admin_client.patch(SITE_CONFIG_URL, json={"theme": {"colors": {"header": {"bg": "#123456"}}}})

    header_nav = _get_header_nav(admin_client)
    assert header_nav["background_color"] is None
    assert header_nav["inherited"]["background_color"] == "#123456"
    public = admin_client.get("/api/public/v1/header-nav").json()["data"]
    assert public["background_color"] == "#123456"


@pytest.mark.parametrize("field", HEADER_NAV_ENUM_FIELDS)
def test_put_header_nav_rejects_unknown_enum_value(admin_client: TestClient, field: str) -> None:
    payload = {**HEADER_NAV_UPDATE, field: "not-a-value"}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


def test_put_header_nav_rejects_non_boolean_sticky(admin_client: TestClient) -> None:
    payload = {**HEADER_NAV_UPDATE, "sticky": "sometimes"}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


@pytest.mark.xfail(
    strict=True,
    reason="Tenancy plan S2: request schemas do not forbid unknown fields yet",
)
def test_put_header_nav_rejects_unknown_field(admin_client: TestClient) -> None:
    payload = {**HEADER_NAV_UPDATE, "typo_field": 1}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


@pytest.mark.xfail(
    strict=True,
    reason="Validation errors use FastAPI's detail body, not the API envelope",
)
def test_put_header_nav_validation_error_uses_envelope(admin_client: TestClient) -> None:
    payload = {**HEADER_NAV_UPDATE, "layout_preset": "not-a-layout"}

    res = admin_client.put(URL, json=payload)

    assert_api_error(
        res,
        resource=RESOURCE,
        action="update",
        code="VALIDATION_ERROR",
        status_code=422,
    )
