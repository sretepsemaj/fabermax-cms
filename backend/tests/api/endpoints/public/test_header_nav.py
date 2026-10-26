from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.support.api import assert_api_success
from tests.support.contracts.header_nav import assert_header_nav_contract
from tests.support.payloads.header_nav import (
    HEADER_NAV_INHERITED_FIELDS,
    HEADER_NAV_UPDATE,
)

URL = "/api/public/v1/header-nav"
RESOURCE = "public.header_nav"


def test_get_public_header_nav_needs_no_login(client: TestClient) -> None:
    res = client.get(URL)

    body = assert_api_success(res, resource=RESOURCE, action="get")
    assert_header_nav_contract(body["data"])


def test_get_public_header_nav_reflects_admin_update(admin_client: TestClient) -> None:
    admin_client.put("/api/admin/v1/header-nav", json=HEADER_NAV_UPDATE)

    res = admin_client.get(URL)

    header_nav = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    for key, expected in HEADER_NAV_UPDATE.items():
        assert header_nav[key] == expected, key


def test_get_public_header_nav_inherits_site_config_header_colors(
    admin_client: TestClient,
) -> None:
    admin_client.put(
        "/api/admin/v1/header-nav",
        json={**HEADER_NAV_UPDATE, "background_color": None},
    )
    admin_client.patch(
        "/api/admin/v1/site-config",
        json={"theme": {"colors": {"header": {"bg": "#123456"}}}},
    )

    res = admin_client.get(URL)

    header_nav = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert header_nav["background_color"] == "#123456"


@pytest.mark.parametrize(("field", "theme_path"), HEADER_NAV_INHERITED_FIELDS)
def test_get_public_header_nav_uses_theme_value_for_blank_field(
    admin_client: TestClient,
    field: str,
    theme_path: tuple[str, ...],
) -> None:
    blank = {**HEADER_NAV_UPDATE, **{name: None for name, _ in HEADER_NAV_INHERITED_FIELDS}}
    admin_client.put("/api/admin/v1/header-nav", json=blank)
    theme = admin_client.get("/api/admin/v1/site-config").json()["data"]["theme"]
    expected: Any = theme
    for key in theme_path:
        expected = expected[key]

    res = admin_client.get(URL)

    header_nav = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert expected is not None
    assert header_nav[field] == expected
