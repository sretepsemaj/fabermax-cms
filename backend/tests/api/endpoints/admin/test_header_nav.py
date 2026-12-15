from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.header_nav import assert_header_nav_contract
from tests.support.helpers.sites import TwoSiteOwners
from tests.support.payloads.header_nav import (
    HEADER_NAV_ENUM_FIELDS,
    HEADER_NAV_REMOVED_FIELDS,
    HEADER_NAV_UPDATE,
)

URL = "/api/admin/v1/header-nav"
RESOURCE = "admin.header_nav"


def _get_header_nav(client: TestClient) -> dict[str, Any]:
    return assert_api_success(client.get(URL), resource=RESOURCE, action="get")["data"]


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
    assert_header_nav_contract(header_nav)
    assert header_nav["layout_preset"] == "logo-site-inline-split"
    assert header_nav["sticky"] is True
    assert header_nav["border_thickness"] == "thin"


def test_put_header_nav_returns_updated_values(admin_client: TestClient) -> None:
    res = admin_client.put(URL, json=HEADER_NAV_UPDATE)

    header_nav = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert_header_nav_contract(header_nav)
    for key, expected in HEADER_NAV_UPDATE.items():
        assert header_nav[key] == expected, key


@pytest.mark.parametrize("preset", ["theme_inline_split", "brand_action"])
def test_put_header_nav_persists_theme_aligned_layout(admin_client: TestClient, preset: str) -> None:
    res = admin_client.put(URL, json={**HEADER_NAV_UPDATE, "layout_preset": preset})
    assert_api_success(res, resource=RESOURCE, action="update")
    assert _get_header_nav(admin_client)["layout_preset"] == preset


def test_put_header_nav_persists(admin_client: TestClient) -> None:
    admin_client.put(URL, json=HEADER_NAV_UPDATE)

    header_nav = _get_header_nav(admin_client)

    for key, expected in HEADER_NAV_UPDATE.items():
        assert header_nav[key] == expected, key


@pytest.mark.parametrize("field", HEADER_NAV_REMOVED_FIELDS)
def test_put_header_nav_rejects_removed_theme_field(admin_client: TestClient, field: str) -> None:
    payload = {**HEADER_NAV_UPDATE, field: "#123456"}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


def test_saving_header_unchanged_round_trips(admin_client: TestClient) -> None:
    admin_client.put(URL, json=HEADER_NAV_UPDATE)
    current = _get_header_nav(admin_client)
    payload = {key: value for key, value in current.items() if key not in {"id", "updated_at"}}

    res = admin_client.put(URL, json=payload)

    saved = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert {key: saved[key] for key in payload} == payload


def test_get_header_nav_does_not_change_with_site_theme(admin_client: TestClient) -> None:
    before = _get_header_nav(admin_client)

    admin_client.patch(
        "/api/admin/v1/site-config",
        json={"theme": {"colors": {"header": {"bg": "#123456"}}, "fonts": {"nav": "ubuntu"}}},
    )

    assert _get_header_nav(admin_client) == before


@pytest.mark.parametrize("field", HEADER_NAV_ENUM_FIELDS)
def test_put_header_nav_rejects_unknown_enum_value(admin_client: TestClient, field: str) -> None:
    payload = {**HEADER_NAV_UPDATE, field: "not-a-value"}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


def test_put_header_nav_rejects_non_boolean_sticky(admin_client: TestClient) -> None:
    payload = {**HEADER_NAV_UPDATE, "sticky": "sometimes"}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


def test_put_header_nav_rejects_unknown_field(admin_client: TestClient) -> None:
    payload = {**HEADER_NAV_UPDATE, "typo_field": 1}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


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


def test_header_nav_changes_stay_on_their_own_site(sites: TwoSiteOwners) -> None:
    before = _get_header_nav(sites.customer.client)

    res = sites.landing.client.put(URL, json=HEADER_NAV_UPDATE)

    assert_api_success(res, resource=RESOURCE, action="update")
    assert _get_header_nav(sites.customer.client) == before
    assert _get_header_nav(sites.landing.client)["layout_preset"] == HEADER_NAV_UPDATE["layout_preset"]
