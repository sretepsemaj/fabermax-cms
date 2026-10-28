from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.helpers.menu import lines, menu_after, shop_site


def test_hiding_a_page_takes_it_out_of_the_menu(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)

    menu = menu_after(admin_client, "visibility", {"page_id": ids["about"], "in_menu": False})

    assert lines(menu) == ["Earrings", "Necklaces", "Contact"]
    assert [item["label"] for item in menu["hidden"]] == ["About"]


def test_hiding_a_group_moves_its_pages_up_in_its_place(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)
    jewelry = menu_after(admin_client, "group", {"page_ids": [ids["earrings"], ids["necklaces"]], "label": "Jewelry"}, "create")

    menu = menu_after(admin_client, "visibility", {"page_id": jewelry["items"][0]["page_id"], "in_menu": False})

    assert lines(menu) == ["Earrings", "Necklaces", "About", "Contact"]


def test_showing_a_page_adds_it_at_the_end(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)
    menu_after(admin_client, "visibility", {"page_id": ids["about"], "in_menu": False})

    menu = menu_after(admin_client, "visibility", {"page_id": ids["about"], "in_menu": True})

    assert lines(menu) == ["Earrings", "Necklaces", "Contact", "About"]
