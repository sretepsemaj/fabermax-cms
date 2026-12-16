from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.api import assert_api_error
from tests.support.helpers.menu import URL, lines, read_menu, shop_site


def test_get_menu_requires_admin(client: TestClient) -> None:
    assert_api_error(client.get(URL), resource="admin.auth", action="get", code="ADMIN_AUTH_UNAUTHORIZED", status_code=401)


def test_menu_lists_pages_in_menu_order_without_home(admin_client: TestClient) -> None:
    shop_site(admin_client)

    assert lines(read_menu(admin_client)) == ["Earrings", "Necklaces", "About", "Contact"]


def test_pages_out_of_the_menu_are_listed_apart_excluding_home(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)
    admin_client.patch(f"/api/admin/v1/pages/{ids['about']}", json={"show_in_nav": False})

    menu = read_menu(admin_client)

    assert [item["label"] for item in menu["hidden"]] == ["About"]


def test_explicit_home_membership_round_trip(admin_client: TestClient) -> None:
    """DES-MNU-1: actual PATCH, fresh page read and menu order."""
    ids = shop_site(admin_client)
    url = f"/api/admin/v1/pages/{ids['home']}"
    for value in (True, False):
        assert admin_client.patch(url, json={"show_in_nav": value, "nav_order": 0}).is_success
        saved = admin_client.get(url).json()['data']['page']
        assert saved['show_in_nav'] is value and saved['path'] == '/'
        assert lines(read_menu(admin_client)) == ["Earrings", "Necklaces", "About", "Contact"]
        assert all(item['page_id'] != ids['home'] for item in read_menu(admin_client)['hidden'])


def test_a_new_menu_has_nothing_to_undo(admin_client: TestClient) -> None:
    shop_site(admin_client)

    assert read_menu(admin_client)["can_undo"] is False
