from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.helpers.menu import lines, menu_after, shop_site


def test_rename_changes_the_menu_label_not_the_page_title(admin_client: TestClient) -> None:
    ids = shop_site(admin_client)

    menu = menu_after(admin_client, "rename", {"page_id": ids["about"], "label": "My story"})

    assert "My story" in lines(menu)
    assert admin_client.get(f"/api/admin/v1/pages/{ids['about']}").json()["data"]["page"]["title"] == "About"
