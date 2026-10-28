from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.api import assert_api_error, assert_api_success
from tests.support.helpers.sites import TwoSiteOwners

URL = "/api/admin/v1/site-config/style-guide"
SETTINGS = "/api/admin/v1/site-config"
RESOURCE = "admin.site_config"
GUIDE = "Generous white space. Products on transparent backgrounds. Warm, personal tone."


def _guide(client: TestClient) -> str:
    return assert_api_success(client.get(URL), resource=RESOURCE, action="get")["data"]["style_guide"]["style_guide"]


def test_style_guide_requires_admin(client: TestClient) -> None:
    assert_api_error(client.get(URL), resource="admin.auth", action="get", code="ADMIN_AUTH_UNAUTHORIZED", status_code=401)


def test_a_new_site_has_an_empty_style_guide(admin_client: TestClient) -> None:
    assert _guide(admin_client) == ""


def test_put_style_guide_saves_it_trimmed(admin_client: TestClient) -> None:
    res = admin_client.put(URL, json={"style_guide": f"  {GUIDE}\n"})

    assert assert_api_success(res, resource=RESOURCE, action="update")["data"]["style_guide"]["style_guide"] == GUIDE
    assert _guide(admin_client) == GUIDE


def test_put_style_guide_rejects_a_very_long_text(admin_client: TestClient) -> None:
    res = admin_client.put(URL, json={"style_guide": "x" * 2001})

    assert_api_error(res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422)


def test_put_style_guide_rejects_unknown_fields(admin_client: TestClient) -> None:
    res = admin_client.put(URL, json={"style_guide": GUIDE, "tone": "warm"})

    assert_api_error(res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422)


def test_saving_all_settings_keeps_the_style_guide(admin_client: TestClient) -> None:
    admin_client.put(URL, json={"style_guide": GUIDE})
    settings = admin_client.get(SETTINGS).json()["data"]

    admin_client.put(SETTINGS, json={"identity": {"site_name": "Renamed"}, "theme": settings["theme"], "seo_defaults": {}})

    assert _guide(admin_client) == GUIDE


def test_the_style_guide_is_not_in_the_public_settings(admin_client: TestClient, client: TestClient) -> None:
    admin_client.put(URL, json={"style_guide": GUIDE})

    public = client.get("/api/public/v1/site-config").json()["data"]

    assert "style_guide" not in public and GUIDE not in str(public)


def test_a_style_guide_belongs_to_one_site(sites: TwoSiteOwners) -> None:
    sites.landing.client.put(URL, json={"style_guide": GUIDE})

    assert _guide(sites.customer.client) == ""
