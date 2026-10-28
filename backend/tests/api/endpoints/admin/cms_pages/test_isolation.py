from __future__ import annotations

from typing import Any

from fastapi.testclient import TestClient

from tests.support.api import assert_api_success
from tests.support.helpers.cms_pages import (
    RESOURCE,
    URL,
    assert_page_not_found,
    page_url,
)
from tests.support.helpers.sites import TwoSiteOwners
from tests.support.payloads.cms_pages import page_payload


def _create(client: TestClient, path: str, title: str = "Test Page") -> dict[str, Any]:
    res = client.post(URL, json=page_payload(path, title=title))
    return assert_api_success(res, resource=RESOURCE, action="create", status_code=201)["data"]["page"]


def _paths(client: TestClient) -> set[str]:
    items = assert_api_success(client.get(URL), resource=RESOURCE, action="list")["data"]["items"]
    return {page["path"] for page in items}


def test_page_list_shows_only_the_sites_own_pages(sites: TwoSiteOwners) -> None:
    _create(sites.landing.client, "/pricing")
    _create(sites.customer.client, "/series")

    assert _paths(sites.landing.client) == {"/pricing"}
    assert _paths(sites.customer.client) == {"/series"}


def test_another_sites_page_is_not_found_on_read(sites: TwoSiteOwners) -> None:
    page = _create(sites.landing.client, "/pricing")

    res = sites.customer.client.get(page_url(page["id"]))

    assert_page_not_found(res, "get")


def test_another_sites_page_cannot_be_updated(sites: TwoSiteOwners) -> None:
    page = _create(sites.landing.client, "/pricing", title="Pricing")

    res = sites.customer.client.patch(page_url(page["id"]), json={"title": "Taken over"})

    assert_page_not_found(res, "update")
    still = sites.landing.client.get(page_url(page["id"]))
    assert assert_api_success(still, resource=RESOURCE, action="get")["data"]["page"]["title"] == "Pricing"


def test_another_sites_page_cannot_be_deleted(sites: TwoSiteOwners) -> None:
    page = _create(sites.landing.client, "/pricing")

    res = sites.customer.client.delete(page_url(page["id"]))

    assert_page_not_found(res, "delete")
    assert _paths(sites.landing.client) == {"/pricing"}


def test_two_sites_can_each_have_a_page_at_the_same_path(sites: TwoSiteOwners) -> None:
    _create(sites.landing.client, "/about", title="About FaberMax")
    _create(sites.customer.client, "/about", title="About Wendy")

    assert _paths(sites.landing.client) == {"/about"}
    assert _paths(sites.customer.client) == {"/about"}


def test_a_page_cannot_sit_under_another_sites_page(sites: TwoSiteOwners) -> None:
    other = sites.landing.client.post(URL, json=page_payload("/jewelry")).json()["data"]["page"]

    res = sites.customer.client.post(URL, json={**page_payload("/earrings"), "nav_parent_id": other["id"]})

    assert res.status_code == 422
    assert res.json()["error"]["code"] == "ADMIN_PAGE_NAV_PARENT_UNKNOWN"
