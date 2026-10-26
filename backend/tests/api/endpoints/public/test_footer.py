from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.api import assert_api_success
from tests.support.contracts.footer import assert_footer_contract
from tests.support.helpers.sites import TwoSiteOwners, on_site
from tests.support.payloads.footer import FOOTER_UPDATE

URL = "/api/public/v1/footer"
RESOURCE = "public.footer"


def test_get_public_footer_needs_no_login(client: TestClient) -> None:
    res = client.get(URL)

    body = assert_api_success(res, resource=RESOURCE, action="get")
    assert_footer_contract(body["data"])


def test_get_public_footer_reflects_admin_update(admin_client: TestClient) -> None:
    admin_client.put("/api/admin/v1/footer", json=FOOTER_UPDATE)

    res = admin_client.get(URL)

    footer = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    for key, expected in FOOTER_UPDATE.items():
        assert footer[key] == expected, key


def test_public_footer_shows_each_sites_own_settings(client: TestClient, sites: TwoSiteOwners) -> None:
    landing_before = assert_api_success(
        client.get(URL, headers=on_site(sites.landing.site)), resource=RESOURCE, action="get"
    )["data"]

    saved = sites.customer.client.put("/api/admin/v1/footer", json=FOOTER_UPDATE)
    assert saved.status_code == 200, saved.text

    landing = assert_api_success(client.get(URL, headers=on_site(sites.landing.site)), resource=RESOURCE, action="get")
    customer = assert_api_success(sites.customer.client.get(URL), resource=RESOURCE, action="get")
    assert (landing["data"]) == (landing_before)
    assert customer["data"]["layout_preset"] == FOOTER_UPDATE["layout_preset"]
