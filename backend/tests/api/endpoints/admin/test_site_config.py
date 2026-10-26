from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.site_config import (
    assert_site_config_contract,
    assert_site_config_matches_update,
)
from tests.support.payloads.site_config import SITE_CONFIG_UPDATE

URL = "/api/admin/v2/site-config"
RESOURCE = "admin.site_config"


def _get_site_config(client: TestClient) -> dict[str, Any]:
    return assert_api_success(client.get(URL), resource=RESOURCE, action="get")["data"]


def _without_updated_at(site_config: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in site_config.items() if key != "updated_at"}


@pytest.mark.parametrize(
    ("method", "body"),
    [("get", None), ("put", SITE_CONFIG_UPDATE), ("patch", {"seo_defaults": {"title": "X"}})],
)
def test_site_config_route_requires_admin(
    client: TestClient,
    method: str,
    body: dict[str, Any] | None,
) -> None:
    res = client.request(method.upper(), URL, json=body)

    assert_api_error(
        res,
        resource="admin.auth",
        action="get",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )


def test_get_site_config_returns_defaults_on_fresh_install(admin_client: TestClient) -> None:
    res = admin_client.get(URL)

    site_config = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert_site_config_contract(site_config)
    assert site_config["identity"]["site_name"] == "My Site"
    assert site_config["theme"]["colors"]["header"]["bg"] is not None


def test_put_site_config_returns_updated_values(admin_client: TestClient) -> None:
    res = admin_client.put(URL, json=SITE_CONFIG_UPDATE)

    site_config = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert_site_config_contract(site_config)
    assert_site_config_matches_update(site_config, SITE_CONFIG_UPDATE)


def test_put_site_config_persists(admin_client: TestClient) -> None:
    admin_client.put(URL, json=SITE_CONFIG_UPDATE)

    site_config = _get_site_config(admin_client)

    assert_site_config_matches_update(site_config, SITE_CONFIG_UPDATE)


def test_put_site_config_fills_omitted_theme_values_with_defaults(
    admin_client: TestClient,
) -> None:
    defaults = _get_site_config(admin_client)["theme"]

    res = admin_client.put(URL, json={"identity": {"site_name": "Only A Name"}})

    theme = assert_api_success(res, resource=RESOURCE, action="update")["data"]["theme"]
    assert theme["layout"] == defaults["layout"]
    assert theme["radius"] == defaults["radius"]
    assert theme["colors"]["header"] == defaults["colors"]["header"]


def test_put_site_config_mirrors_theme_brand_font_into_brand(admin_client: TestClient) -> None:
    payload = {**SITE_CONFIG_UPDATE, "brand": {"site_name_font": "Ignored, serif"}}

    res = admin_client.put(URL, json=payload)

    site_config = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert site_config["brand"]["site_name_font"] == SITE_CONFIG_UPDATE["theme"]["fonts"]["brand"]


def test_put_site_config_mirrors_nested_colors_into_flat_fields(
    admin_client: TestClient,
) -> None:
    res = admin_client.put(URL, json=SITE_CONFIG_UPDATE)

    colors = assert_api_success(res, resource=RESOURCE, action="update")["data"]["theme"]["colors"]
    assert colors["bg"] == colors["page"]["bg"]
    assert colors["text"] == colors["page"]["text"]
    assert colors["button_bg"] == colors["button"]["bg"]
    assert colors["button_text_hover"] == colors["button"]["text_hover"]


def test_patch_site_config_changes_only_given_fields(admin_client: TestClient) -> None:
    admin_client.put(URL, json=SITE_CONFIG_UPDATE)
    before = _get_site_config(admin_client)

    res = admin_client.patch(URL, json={"seo_defaults": {"title": "Patched title"}})

    after = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert after["seo_defaults"] == {**before["seo_defaults"], "title": "Patched title"}
    expected = _without_updated_at(before)
    expected["seo_defaults"] = after["seo_defaults"]
    assert _without_updated_at(after) == expected


def test_patch_site_config_merges_nested_theme_values(admin_client: TestClient) -> None:
    admin_client.put(URL, json=SITE_CONFIG_UPDATE)

    res = admin_client.patch(URL, json={"theme": {"colors": {"header": {"bg": "#123456"}}}})

    theme = assert_api_success(res, resource=RESOURCE, action="update")["data"]["theme"]
    expected_header = {**SITE_CONFIG_UPDATE["theme"]["colors"]["header"], "bg": "#123456"}
    assert theme["colors"]["header"] == expected_header
    assert theme["colors"]["footer"] == SITE_CONFIG_UPDATE["theme"]["colors"]["footer"]
    assert theme["fonts"] == SITE_CONFIG_UPDATE["theme"]["fonts"]


def test_patch_site_config_persists(admin_client: TestClient) -> None:
    admin_client.patch(URL, json={"identity": {"site_name": "Patched Site"}})

    site_config = _get_site_config(admin_client)

    assert site_config["identity"]["site_name"] == "Patched Site"


def test_put_site_config_rejects_non_string_site_name(admin_client: TestClient) -> None:
    payload = {**SITE_CONFIG_UPDATE, "identity": {"site_name": ["not", "a", "string"]}}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


def test_patch_site_config_rejects_non_object_theme(admin_client: TestClient) -> None:
    res = admin_client.patch(URL, json={"theme": "dark"})

    assert res.status_code == 422, res.text


def test_patch_site_config_rejects_null_site_name(admin_client: TestClient) -> None:
    res = admin_client.patch(URL, json={"identity": {"site_name": None}})

    assert res.status_code == 422, res.text


def test_rejected_null_site_name_leaves_site_readable(admin_client: TestClient) -> None:
    before = assert_api_success(admin_client.get(URL), resource=RESOURCE, action="get")

    admin_client.patch(URL, json={"identity": {"site_name": None}})

    after = assert_api_success(admin_client.get(URL), resource=RESOURCE, action="get")
    assert after["data"]["identity"]["site_name"] == before["data"]["identity"]["site_name"]
    header = admin_client.get("/api/admin/v1/header-nav")
    assert header.status_code == 200, header.text


@pytest.mark.xfail(
    strict=True,
    reason="Tenancy plan S2: request schemas do not forbid unknown fields yet",
)
def test_put_site_config_rejects_unknown_field(admin_client: TestClient) -> None:
    payload = {**SITE_CONFIG_UPDATE, "typo_field": 1}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


@pytest.mark.xfail(
    strict=True,
    reason="Validation errors use FastAPI's detail body, not the API envelope",
)
def test_put_site_config_validation_error_uses_envelope(admin_client: TestClient) -> None:
    payload = {**SITE_CONFIG_UPDATE, "identity": {"site_name": ["not", "a", "string"]}}

    res = admin_client.put(URL, json=payload)

    assert_api_error(
        res,
        resource=RESOURCE,
        action="update",
        code="VALIDATION_ERROR",
        status_code=422,
    )
