from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.helpers.menu import lines, menu_after, shop_site


def test_move_up_swaps_with_the_page_above(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)

    menu = menu_after(admin_client, "move", {"page_id": ids["about"], "direction": "up"})

    assert lines(menu) == ["Earrings", "About", "Necklaces", "Contact"]


def test_move_down_at_the_end_stays(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)

    menu = menu_after(admin_client, "move", {"page_id": ids["contact"], "direction": "down"})

    assert lines(menu) == ["Earrings", "Necklaces", "About", "Contact"]


def test_move_within_a_group_stays_in_the_group(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)
    menu_after(admin_client, "group", {"page_ids": [ids["earrings"], ids["necklaces"]], "label": "Jewelry"}, "create")

    menu = menu_after(admin_client, "move", {"page_id": ids["necklaces"], "direction": "up"})

    assert lines(menu)[:3] == ["Jewelry", "  Necklaces", "  Earrings"]


def test_menu_numbers_are_tidy_after_a_move(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)
    menu_after(admin_client, "move", {"page_id": ids["about"], "direction": "up"})

    orders = [admin_client.get(f"/api/admin/v1/pages/{ids[key]}").json()["data"]["page"]["nav_order"]
              for key in ("earrings", "about", "necklaces", "contact")]

    assert orders == [1, 2, 3, 4]
