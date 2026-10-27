from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.api import assert_api_success
from tests.support.contracts.site_profile import assert_site_profile_contract
from tests.support.helpers.sites import TwoSiteOwners, on_site
from tests.support.payloads.site_profile import (
    SITE_PROFILE_REPLACE,
    SITE_PROFILE_REPLACE_RESULT,
)

URL = "/api/public/v1/site-profile"
RESOURCE = "public.site_profile"


def test_get_public_site_profile_needs_no_login(client: TestClient) -> None:
    res = client.get(URL)

    body = assert_api_success(res, resource=RESOURCE, action="get")
    assert_site_profile_contract(body["data"])


def test_get_public_site_profile_reflects_admin_update(admin_client: TestClient) -> None:
    admin_client.put("/api/admin/v1/site-profile", json=SITE_PROFILE_REPLACE)

    res = admin_client.get(URL)

    site_profile = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    for key, expected in SITE_PROFILE_REPLACE_RESULT.items():
        assert site_profile[key] == expected, key


def test_public_site_profile_shows_each_sites_own_settings(client: TestClient, sites: TwoSiteOwners) -> None:
    landing_before = assert_api_success(
        client.get(URL, headers=on_site(sites.landing.site)), resource=RESOURCE, action="get"
    )["data"]

    saved = sites.customer.client.put("/api/admin/v1/site-profile", json=SITE_PROFILE_REPLACE)
    assert saved.status_code == 200, saved.text

    landing = assert_api_success(client.get(URL, headers=on_site(sites.landing.site)), resource=RESOURCE, action="get")
    customer = assert_api_success(sites.customer.client.get(URL), resource=RESOURCE, action="get")
    assert (landing["data"]) == (landing_before)
    assert customer["data"]["label"] == SITE_PROFILE_REPLACE["label"]
