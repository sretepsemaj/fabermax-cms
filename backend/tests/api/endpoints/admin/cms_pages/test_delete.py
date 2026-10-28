from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.api import assert_api_success
from tests.support.contracts.cms_pages import (
    assert_page_delete_data,
)
from tests.support.helpers.cms_pages import (
    MISSING_ID,
    RESOURCE,
    URL,
    assert_page_not_found,
    page_url,
)
from tests.support.payloads.cms_pages import (
    create_page,
    page_payload,
)


def test_delete_page_returns_deleted_id(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/about"))

    res = admin_client.delete(page_url(created["id"]))

    body = assert_api_success(res, resource=RESOURCE, action="delete")
    assert_page_delete_data(body["data"], page_id=created["id"])


def test_get_deleted_page_returns_404(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/about"))
    admin_client.delete(page_url(created["id"]))

    res = admin_client.get(page_url(created["id"]))

    assert_page_not_found(res, "get")


def test_delete_page_frees_its_path(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/about"))
    admin_client.delete(page_url(created["id"]))

    res = admin_client.post(URL, json=page_payload("/about"))

    assert_api_success(res, resource=RESOURCE, action="create", status_code=201)


def test_delete_unknown_page_returns_404(admin_client: TestClient) -> None:
    res = admin_client.delete(page_url(MISSING_ID))

    assert_page_not_found(res, "delete")


def test_deleting_a_page_moves_its_menu_pages_to_the_top(admin_client: TestClient) -> None:
    jewelry = create_page(admin_client, page_payload("/jewelry"))
    earrings = create_page(admin_client, {**page_payload("/earrings"), "nav_parent_id": jewelry["id"]})

    admin_client.delete(page_url(jewelry["id"]))

    assert admin_client.get(page_url(earrings["id"])).json()["data"]["page"]["nav_parent_id"] is None
