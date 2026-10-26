from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.footer import assert_footer_contract
from tests.support.payloads.footer import FOOTER_UPDATE

URL = "/api/admin/v1/footer"
RESOURCE = "admin.footer"


def test_get_footer_requires_admin(client: TestClient) -> None:
    res = client.get(URL)

    assert_api_error(
        res,
        resource="admin.auth",
        action="get",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )


def test_put_footer_requires_admin(client: TestClient) -> None:
    res = client.put(URL, json=FOOTER_UPDATE)

    assert_api_error(
        res,
        resource="admin.auth",
        action="get",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )


def test_get_footer_returns_defaults_on_fresh_install(admin_client: TestClient) -> None:
    res = admin_client.get(URL)

    body = assert_api_success(res, resource=RESOURCE, action="get")
    assert_footer_contract(body["data"])


def test_put_footer_returns_updated_values(admin_client: TestClient) -> None:
    res = admin_client.put(URL, json=FOOTER_UPDATE)

    body = assert_api_success(res, resource=RESOURCE, action="update")
    footer = body["data"]
    assert_footer_contract(footer)
    for key, expected in FOOTER_UPDATE.items():
        assert footer[key] == expected, key


def test_put_footer_persists(admin_client: TestClient) -> None:
    admin_client.put(URL, json=FOOTER_UPDATE)

    res = admin_client.get(URL)

    footer = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    for key, expected in FOOTER_UPDATE.items():
        assert footer[key] == expected, key


def test_put_footer_rejects_unknown_layout_preset(admin_client: TestClient) -> None:
    payload = {**FOOTER_UPDATE, "layout_preset": "not-a-layout"}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


@pytest.mark.xfail(
    strict=True,
    reason="Tenancy plan S2: request schemas do not forbid unknown fields yet",
)
def test_put_footer_rejects_unknown_field(admin_client: TestClient) -> None:
    payload = {**FOOTER_UPDATE, "typo_field": 1}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


@pytest.mark.xfail(
    strict=True,
    reason="Validation errors use FastAPI's detail body, not the API envelope",
)
def test_put_footer_validation_error_uses_envelope(admin_client: TestClient) -> None:
    payload = {**FOOTER_UPDATE, "layout_preset": "not-a-layout"}

    res = admin_client.put(URL, json=payload)

    assert_api_error(
        res,
        resource=RESOURCE,
        action="update",
        code="VALIDATION_ERROR",
        status_code=422,
    )
