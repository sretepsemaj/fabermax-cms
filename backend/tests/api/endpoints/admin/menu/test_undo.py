from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.api import assert_api_error
from tests.support.helpers.menu import (
    RESOURCE,
    URL,
    lines,
    menu_after,
    read_menu,
    shop_site,
)


def test_undo_takes_back_a_group_and_removes_the_page_it_made(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)
    group = menu_after(admin_client, "group", {"page_ids": [ids["earrings"], ids["necklaces"]], "label": "Jewelry"}, "create")

    menu = menu_after(admin_client, "undo", {})

    assert lines(menu) == ["Earrings", "Necklaces", "About", "Contact"]
    assert admin_client.get(f"/api/admin/v1/pages/{group['items'][0]['page_id']}").status_code == 404


def test_undo_takes_back_only_the_last_change(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)
    menu_after(admin_client, "move", {"page_id": ids["about"], "direction": "up"})
    menu_after(admin_client, "rename", {"page_id": ids["contact"], "label": "Write to me"})

    menu = menu_after(admin_client, "undo", {})

    assert lines(menu) == ["Earrings", "About", "Necklaces", "Contact"]


def test_a_change_can_be_undone_and_says_what_it_was(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)
    menu_after(admin_client, "move", {"page_id": ids["about"], "direction": "up"})

    menu = read_menu(admin_client)

    assert (menu["can_undo"], menu["last_change"]) == (True, "move")


def test_undo_with_nothing_to_undo_returns_409(admin_client: TestClient) -> None:
    shop_site(admin_client)

    assert_api_error(admin_client.post(f"{URL}/undo"), resource=RESOURCE, action="update", code="ADMIN_MENU_NOTHING_TO_UNDO", status_code=409)
