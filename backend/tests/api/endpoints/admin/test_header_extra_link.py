"""DES-HDR-3: one extra header link of the site's own, saved whole or not at all."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from tests.support.api import assert_api_success
from tests.support.payloads.header_nav import HEADER_NAV_UPDATE

URL = "/api/admin/v1/header-nav"


def _put(client: TestClient, **link: str):
    return client.put(URL, json={**HEADER_NAV_UPDATE, **link})


def test_a_new_site_has_no_extra_link(admin_client: TestClient) -> None:
    data = assert_api_success(admin_client.get(URL), resource="admin.header_nav", action="get")["data"]
    assert (data["extra_link_label"], data["extra_link_href"]) == ("", "")


@pytest.mark.parametrize("href", ["/login", "https://cms.fabermax.com/login", "http://example.com", "mailto:hello@example.com"])
def test_the_extra_link_is_saved_trimmed_and_read_back(admin_client: TestClient, href: str) -> None:
    assert _put(admin_client, extra_link_label="  Log in ", extra_link_href=f" {href} ").status_code == 200
    data = admin_client.get(URL).json()["data"]
    assert (data["extra_link_label"], data["extra_link_href"]) == ("Log in", href)


def test_the_extra_link_can_be_cleared(admin_client: TestClient) -> None:
    assert _put(admin_client).status_code == 200
    assert _put(admin_client, extra_link_label="", extra_link_href="").status_code == 200
    data = admin_client.get(URL).json()["data"]
    assert (data["extra_link_label"], data["extra_link_href"]) == ("", "")


@pytest.mark.parametrize("label,href", [
    ("Log in", ""), ("", "/login"), ("   ", "/login"), ("x" * 41, "/login"),
    ("Log in", "login"), ("Log in", "//elsewhere.example"), ("Log in", "javascript:alert(1)"),
    ("Log in", "/a b"), ("Log in", "/" + "a" * 500),
])
def test_an_incomplete_or_unsafe_extra_link_is_refused(admin_client: TestClient, label: str, href: str) -> None:
    before = admin_client.get(URL).json()["data"]
    assert _put(admin_client, extra_link_label=label, extra_link_href=href).status_code == 422
    assert admin_client.get(URL).json()["data"] == before
