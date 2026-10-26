from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.api import assert_api_success
from tests.support.contracts.site_config import (
    assert_site_config_contract,
    assert_site_config_matches_update,
)
from tests.support.payloads.site_config import SITE_CONFIG_UPDATE

URL = "/api/public/v1/site-config"
RESOURCE = "public.site_config"
ADMIN_URL = "/api/admin/v1/site-config"


def test_get_public_site_config_needs_no_login(client: TestClient) -> None:
    res = client.get(URL)

    body = assert_api_success(res, resource=RESOURCE, action="get")
    assert_site_config_contract(body["data"])


def test_get_public_site_config_reflects_admin_put(admin_client: TestClient) -> None:
    admin_client.put(ADMIN_URL, json=SITE_CONFIG_UPDATE)

    res = admin_client.get(URL)

    site_config = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert_site_config_matches_update(site_config, SITE_CONFIG_UPDATE)


def test_get_public_site_config_reflects_admin_patch(admin_client: TestClient) -> None:
    admin_client.patch(ADMIN_URL, json={"identity": {"site_name": "Patched Site"}})

    res = admin_client.get(URL)

    site_config = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert site_config["identity"]["site_name"] == "Patched Site"
