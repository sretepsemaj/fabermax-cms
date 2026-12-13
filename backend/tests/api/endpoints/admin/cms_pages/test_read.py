from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.cms_pages import (
    assert_page_data,
    assert_page_list_data,
)
from tests.support.helpers.cms_pages import (
    MISSING_ID,
    RESOURCE,
    URL,
    assert_page_not_found,
    page_url,
)
from tests.support.payloads.cms_pages import (
    LEGACY_PAGE_FIELDS,
    create_page,
    page_payload,
    seed_page_row,
)


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [
        pytest.param("GET", URL, None, id="list"),
        pytest.param("POST", URL, page_payload("/anon"), id="create"),
        pytest.param("GET", f"{URL}/1", None, id="get"),
        pytest.param("PATCH", f"{URL}/1", {"title": "Anon"}, id="update"),
        pytest.param("DELETE", f"{URL}/1", None, id="delete"),
    ],
)
def test_admin_page_routes_require_admin(
    client: TestClient, method: str, path: str, body: dict[str, Any] | None
) -> None:
    res = client.request(method, path, json=body)

    assert_api_error(
        res,
        resource="admin.auth",
        action="get",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )


def test_list_pages_is_empty_on_fresh_install(admin_client: TestClient) -> None:
    res = admin_client.get(URL)

    body = assert_api_success(res, resource=RESOURCE, action="list")
    assert assert_page_list_data(body) == []


def test_list_pages_includes_published_and_unpublished(admin_client: TestClient) -> None:
    create_page(admin_client, page_payload("/public", published=True))
    create_page(admin_client, page_payload("/hidden", published=False))

    res = admin_client.get(URL)

    items = assert_page_list_data(assert_api_success(res, resource=RESOURCE, action="list"))
    assert {item["path"] for item in items} == {"/public", "/hidden"}


def test_list_pages_orders_by_nav_order_then_path(admin_client: TestClient) -> None:
    create_page(admin_client, page_payload("/c", nav_order=2))
    create_page(admin_client, page_payload("/b", nav_order=1))
    create_page(admin_client, page_payload("/a", nav_order=2))

    res = admin_client.get(URL)

    items = assert_page_list_data(res.json())
    assert [item["path"] for item in items] == ["/b", "/a", "/c"]


def test_get_page_returns_page(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/about"))

    res = admin_client.get(page_url(created["id"]))

    body = assert_api_success(res, resource=RESOURCE, action="get")
    private_page = body["data"]["page"]
    assert private_page["seo_unchecked"] is False
    page = assert_page_data({"page": {key: value for key, value in private_page.items() if key != "seo_unchecked"}})
    assert page["id"] == created["id"]
    assert page["path"] == "/about"


def test_get_unpublished_page_returns_page(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/hidden", published=False))

    res = admin_client.get(page_url(created["id"]))

    page = assert_api_success(res, resource=RESOURCE, action="get")["data"]["page"]
    assert page["published"] is False


def test_get_unknown_page_returns_404(admin_client: TestClient) -> None:
    res = admin_client.get(page_url(MISSING_ID))

    assert_page_not_found(res, "get")


def test_list_pages_includes_legacy_row_outside_input_limits(
    admin_client: TestClient, db: Session
) -> None:
    seed_page_row(db, "/legacy", **LEGACY_PAGE_FIELDS)

    res = admin_client.get(URL)

    pages = assert_page_list_data(assert_api_success(res, resource=RESOURCE, action="list"))
    assert [page["path"] for page in pages] == ["/legacy"]


def test_get_legacy_row_outside_input_limits_returns_page(
    admin_client: TestClient, db: Session
) -> None:
    page = seed_page_row(db, "/legacy", **LEGACY_PAGE_FIELDS)

    res = admin_client.get(page_url(page.id))

    data = assert_api_success(res, resource=RESOURCE, action="get")["data"]["page"]
    assert data["seo_title"] == LEGACY_PAGE_FIELDS["seo_title"]


def test_pages_without_a_menu_position_come_first_on_every_database(admin_client: TestClient) -> None:
    # SQLite sorts empty values first and Postgres last; the list must not
    # change order when a site moves from one to the other.
    for path, nav_order in (("/b-second", 2), ("/a-first", 1), ("/home-like", None)):
        res = admin_client.post(URL, json=page_payload(path, nav_order=nav_order))
        assert res.status_code == 201, res.text

    items = assert_api_success(admin_client.get(URL), resource=RESOURCE, action="list")["data"]["items"]

    assert [page["path"] for page in items] == ["/home-like", "/a-first", "/b-second"]
