from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.api import assert_api_error
from tests.support.helpers.menu import RESOURCE, URL, lines, menu_after, shop_site


def _jewelry(client: TestClient, ids: dict[str, int]) -> int:
    menu = menu_after(client, "group", {"page_ids": [ids["earrings"], ids["necklaces"]], "label": "Jewelry"}, "create")
    return menu["items"][0]["page_id"]


def test_ungroup_moves_the_pages_back_after_the_group(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)

    menu = menu_after(admin_client, "ungroup", {"page_id": _jewelry(admin_client, ids)})

    assert lines(menu) == ["Jewelry", "Earrings", "Necklaces", "About", "Contact"]


def test_ungroup_can_hide_the_group_page_in_its_place(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)

    menu = menu_after(admin_client, "ungroup", {"page_id": _jewelry(admin_client, ids), "hide_group_page": True})

    assert lines(menu) == ["Earrings", "Necklaces", "About", "Contact"]
    assert [item["label"] for item in menu["hidden"]] == ["Jewelry"]


def test_ungroup_of_a_page_with_nothing_under_it_returns_422(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)

    res = admin_client.post(f"{URL}/ungroup", json={"page_id": ids["about"]})

    assert_api_error(res, resource=RESOURCE, action="update", code="ADMIN_MENU_NOT_A_GROUP", status_code=422)
