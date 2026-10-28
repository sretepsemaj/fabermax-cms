from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.api import assert_api_error, assert_api_success

URL = "/api/admin/v1/slot-layouts"


def test_slot_layouts_require_admin(client: TestClient) -> None:
    assert_api_error(client.get(URL), resource="admin.auth", action="get", code="ADMIN_AUTH_UNAUTHORIZED", status_code=401)


def test_slot_layouts_lists_the_built_in_layouts_with_their_slots(admin_client: TestClient) -> None:
    items = assert_api_success(admin_client.get(URL), resource="admin.slot_layouts", action="list")["data"]["items"]

    assert [item["key"] for item in items] == [
        "slot_section.feature_split", "slot_section.card_row", "slot_section.collection_showcase",
    ]
    assert all(item["slots"] and item["source"] and item["label"] for item in items)
