from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy.orm import Session

from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.cms_pages import assert_page_data, assert_page_list_data
from tests.support.helpers.sites import TwoSiteOwners, on_site
from tests.support.payloads.cms_pages import (
    ADMIN_PAGES_URL,
    LEGACY_PAGE_FIELDS,
    PAGE_HIDE_UPDATE,
    create_page,
    page_payload,
    seed_page_row,
)

URL = "/api/public/v1/pages"
BY_PATH_URL = f"{URL}/by-path"
RESOURCE = "public.pages"


def _assert_not_found(res: Response) -> None:
    assert_api_error(
        res,
        resource=RESOURCE,
        action="get",
        code="PUBLIC_PAGE_NOT_FOUND",
        status_code=404,
    )


# List


def test_list_public_pages_needs_no_login(client: TestClient) -> None:
    res = client.get(URL)

    body = assert_api_success(res, resource=RESOURCE, action="list")
    assert assert_page_list_data(body) == []


def test_list_public_pages_shows_only_published(admin_client: TestClient) -> None:
    create_page(admin_client, page_payload("/public", published=True))
    create_page(admin_client, page_payload("/hidden", published=False))

    res = admin_client.get(URL)

    items = assert_page_list_data(assert_api_success(res, resource=RESOURCE, action="list"))
    assert [item["path"] for item in items] == ["/public"]
    assert all(item["published"] is True for item in items)


def test_list_public_pages_hides_page_after_unpublish(admin_client: TestClient) -> None:
    page = create_page(admin_client, page_payload("/hidden"))
    admin_client.patch(f"{ADMIN_PAGES_URL}/{page['id']}", json=PAGE_HIDE_UPDATE)

    res = admin_client.get(URL)

    assert assert_page_list_data(res.json()) == []


def test_list_public_pages_hides_deleted_page(admin_client: TestClient) -> None:
    page = create_page(admin_client, page_payload("/gone"))
    admin_client.delete(f"{ADMIN_PAGES_URL}/{page['id']}")

    res = admin_client.get(URL)

    assert assert_page_list_data(res.json()) == []


def test_list_public_pages_orders_by_nav_order_then_path(admin_client: TestClient) -> None:
    create_page(admin_client, page_payload("/c", nav_order=2))
    create_page(admin_client, page_payload("/b", nav_order=1))
    create_page(admin_client, page_payload("/a", nav_order=2))

    res = admin_client.get(URL)

    assert [item["path"] for item in assert_page_list_data(res.json())] == ["/b", "/a", "/c"]


# By path


def test_get_public_page_by_path_returns_page(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/about"))

    res = admin_client.get(BY_PATH_URL, params={"path": "/about"})

    body = assert_api_success(res, resource=RESOURCE, action="get")
    page = assert_page_data(body["data"])
    assert page == created


def test_get_public_page_by_path_matches_list_item(admin_client: TestClient) -> None:
    create_page(admin_client, page_payload("/about"))
    listed = admin_client.get(URL).json()["data"]["items"][0]

    res = admin_client.get(BY_PATH_URL, params={"path": "/about"})

    assert res.json()["data"]["page"] == listed


@pytest.mark.parametrize("path", ["about", "/about/", "//about"])
def test_get_public_page_by_path_normalizes_path(admin_client: TestClient, path: str) -> None:
    create_page(admin_client, page_payload("/about"))

    res = admin_client.get(BY_PATH_URL, params={"path": path})

    page = assert_api_success(res, resource=RESOURCE, action="get")["data"]["page"]
    assert page["path"] == "/about"


def test_get_public_home_page_by_root_path(admin_client: TestClient) -> None:
    create_page(admin_client, page_payload("/", template="home"))

    res = admin_client.get(BY_PATH_URL, params={"path": "/"})

    page = assert_api_success(res, resource=RESOURCE, action="get")["data"]["page"]
    assert page["template"] == "home"


def test_get_unpublished_page_by_path_returns_404(admin_client: TestClient) -> None:
    create_page(admin_client, page_payload("/hidden", published=False))

    res = admin_client.get(BY_PATH_URL, params={"path": "/hidden"})

    _assert_not_found(res)


def test_get_missing_page_by_path_returns_404(client: TestClient) -> None:
    res = client.get(BY_PATH_URL, params={"path": "/missing-page"})

    _assert_not_found(res)


def test_get_page_by_path_without_path_returns_422(client: TestClient) -> None:
    res = client.get(BY_PATH_URL)

    assert res.status_code == 422, res.text


def test_get_public_page_by_path_reflects_admin_update(admin_client: TestClient) -> None:
    page = create_page(admin_client, page_payload("/about"))
    admin_client.patch(f"{ADMIN_PAGES_URL}/{page['id']}", json={"title": "Renamed"})

    res = admin_client.get(BY_PATH_URL, params={"path": "/about"})

    assert res.json()["data"]["page"]["title"] == "Renamed"


def test_list_public_pages_includes_legacy_row_outside_input_limits(
    client: TestClient, db: Session
) -> None:
    seed_page_row(db, "/legacy", **LEGACY_PAGE_FIELDS)

    res = client.get(URL)

    pages = assert_page_list_data(assert_api_success(res, resource=RESOURCE, action="list"))
    assert [page["path"] for page in pages] == ["/legacy"]


def test_public_pages_are_each_sites_own(client: TestClient, sites: TwoSiteOwners) -> None:
    sites.landing.client.post("/api/admin/v1/pages", json=page_payload("/pricing"))
    sites.customer.client.post("/api/admin/v1/pages", json=page_payload("/series"))

    landing = client.get(URL, headers=on_site(sites.landing.site))
    customer = sites.customer.client.get(URL)

    landing_paths = {page["path"] for page in assert_api_success(landing, resource=RESOURCE, action="list")["data"]["items"]}
    customer_paths = {page["path"] for page in assert_api_success(customer, resource=RESOURCE, action="list")["data"]["items"]}
    assert (landing_paths, customer_paths) == ({"/pricing"}, {"/series"})


def test_public_page_by_path_does_not_find_another_sites_page(sites: TwoSiteOwners) -> None:
    sites.landing.client.post("/api/admin/v1/pages", json=page_payload("/pricing"))

    res = sites.customer.client.get(BY_PATH_URL, params={"path": "/pricing"})

    assert res.status_code == 404, res.text
