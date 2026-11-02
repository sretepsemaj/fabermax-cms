from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import FooterSettings
from app.services.sites.context import active_site_id
from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.footer import assert_footer_contract
from tests.support.helpers.sites import TwoSiteOwners
from tests.support.payloads.footer import FOOTER_REMOVED_FIELDS, FOOTER_UPDATE

URL = "/api/admin/v1/footer"
RESOURCE = "admin.footer"


def _get_footer(client: TestClient) -> dict[str, Any]:
    return assert_api_success(client.get(URL), resource=RESOURCE, action="get")["data"]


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


@pytest.mark.parametrize("field", FOOTER_REMOVED_FIELDS)
def test_put_footer_rejects_removed_theme_field(admin_client: TestClient, field: str) -> None:
    payload = {**FOOTER_UPDATE, field: "#123456"}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


def test_saving_footer_unchanged_round_trips(admin_client: TestClient) -> None:
    # The old admin GET returned theme colours, so an unchanged save froze them
    # into the footer (audit C11). The footer now has no colours to freeze.
    admin_client.put(URL, json=FOOTER_UPDATE)
    current = _get_footer(admin_client)
    payload = {key: value for key, value in current.items() if key not in {"id", "updated_at"}}

    res = admin_client.put(URL, json=payload)

    saved = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert {key: saved[key] for key in payload} == payload


def test_get_footer_does_not_change_with_site_theme(admin_client: TestClient) -> None:
    before = _get_footer(admin_client)

    admin_client.patch("/api/admin/v1/site-config", json={"theme": {"colors": {"footer": {"bg": "#123456"}}}})

    assert _get_footer(admin_client) == before


def test_put_footer_rejects_content_json_field_name(admin_client: TestClient) -> None:
    payload = {key: value for key, value in FOOTER_UPDATE.items() if key != "content"}
    payload["content_json"] = FOOTER_UPDATE["content"]

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


@pytest.mark.parametrize(
    "content",
    [
        {"copyright": {"mode": "bogus"}},
        {"custom_links": "notalist"},
        {"custom_links": [{"label": "No id", "href": "/x"}]},
        {"custom_links": [{"id": "a", "target": "popup"}]},
        {"tagline": "ok", "typo_key": 1},
    ],
)
def test_put_footer_rejects_invalid_content(admin_client: TestClient, content: dict[str, Any]) -> None:
    res = admin_client.put(URL, json={**FOOTER_UPDATE, "content": content})

    assert res.status_code == 422, res.text


def test_put_footer_trims_content_text(admin_client: TestClient) -> None:
    content = {**FOOTER_UPDATE["content"], "tagline": "  Spaced tagline  "}

    res = admin_client.put(URL, json={**FOOTER_UPDATE, "content": content})

    footer = assert_api_success(res, resource=RESOURCE, action="update")["data"]
    assert footer["content"]["tagline"] == "Spaced tagline"


def test_get_footer_reads_legacy_content_through_normalizer(admin_client: TestClient, db: Session) -> None:
    db.add(FooterSettings(site_id=active_site_id(db), content_json={"copyright": {"mode": "bogus"}, "custom_links": "notalist"}))
    db.commit()

    footer = _get_footer(admin_client)

    assert_footer_contract(footer)
    assert footer["content"]["copyright"]["mode"] == "generated"
    assert footer["content"]["custom_links"] == []


@pytest.mark.parametrize("preset", ["compact", "columns_v2", "centered_v2", "brand_navigation"])
def test_put_footer_persists_opt_in_layout(admin_client: TestClient, preset: str) -> None:
    res = admin_client.put(URL, json={**FOOTER_UPDATE, "layout_preset": preset})
    assert_api_success(res, resource=RESOURCE, action="update")
    assert _get_footer(admin_client)["layout_preset"] == preset


def test_put_footer_rejects_unknown_layout_preset(admin_client: TestClient) -> None:
    payload = {**FOOTER_UPDATE, "layout_preset": "not-a-layout"}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


def test_put_footer_rejects_unknown_field(admin_client: TestClient) -> None:
    payload = {**FOOTER_UPDATE, "typo_field": 1}

    res = admin_client.put(URL, json=payload)

    assert res.status_code == 422, res.text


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


def test_footer_changes_stay_on_their_own_site(sites: TwoSiteOwners) -> None:
    before = _get_footer(sites.customer.client)

    res = sites.landing.client.put(URL, json=FOOTER_UPDATE)

    assert_api_success(res, resource=RESOURCE, action="update")
    assert _get_footer(sites.customer.client) == before
    assert _get_footer(sites.landing.client)["layout_preset"] == FOOTER_UPDATE["layout_preset"]
