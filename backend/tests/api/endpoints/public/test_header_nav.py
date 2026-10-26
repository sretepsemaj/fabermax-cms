from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.api import assert_api_success
from tests.support.contracts.header_nav import assert_header_nav_contract
from tests.support.helpers.sites import TwoSiteOwners, on_site
from tests.support.payloads.header_nav import HEADER_NAV_UPDATE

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


def test_public_header_nav_shows_each_sites_own_settings(client: TestClient, sites: TwoSiteOwners) -> None:
    landing_before = assert_api_success(
        client.get(URL, headers=on_site(sites.landing.site)), resource=RESOURCE, action="get"
    )["data"]

    saved = sites.customer.client.put("/api/admin/v1/header-nav", json=HEADER_NAV_UPDATE)
    assert saved.status_code == 200, saved.text

    landing = assert_api_success(client.get(URL, headers=on_site(sites.landing.site)), resource=RESOURCE, action="get")
    customer = assert_api_success(sites.customer.client.get(URL), resource=RESOURCE, action="get")
    assert (landing["data"]) == (landing_before)
    assert customer["data"]["layout_preset"] == HEADER_NAV_UPDATE["layout_preset"]
