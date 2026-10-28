from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.api import assert_api_error
from tests.support.helpers.menu import RESOURCE, URL, lines, menu_after, shop_site


def test_a_page_moves_into_a_group_at_its_end(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)
    jewelry = menu_after(admin_client, "group", {"page_ids": [ids["earrings"]], "label": "Jewelry"}, "create")["items"][0]

    menu = menu_after(admin_client, "parent", {"page_id": ids["necklaces"], "parent_id": jewelry["page_id"]})

    assert lines(menu)[:3] == ["Jewelry", "  Earrings", "  Necklaces"]


def test_a_page_moves_out_of_a_group_to_the_end(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)
    menu_after(admin_client, "group", {"page_ids": [ids["earrings"], ids["necklaces"]], "label": "Jewelry"}, "create")

    menu = menu_after(admin_client, "parent", {"page_id": ids["earrings"], "parent_id": None})

    assert lines(menu) == ["Jewelry", "  Necklaces", "About", "Contact", "Earrings"]


def test_a_page_cannot_go_under_a_page_out_of_the_menu(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)
    admin_client.patch(f"/api/admin/v1/pages/{ids['about']}", json={"show_in_nav": False})

    res = admin_client.post(f"{URL}/parent", json={"page_id": ids["contact"], "parent_id": ids["about"]})

    assert_api_error(res, resource=RESOURCE, action="update", code="ADMIN_MENU_PARENT_HIDDEN", status_code=422)
