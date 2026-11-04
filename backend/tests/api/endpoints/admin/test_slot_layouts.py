from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.api import assert_api_error, assert_api_success

URL = "/api/admin/v1/slot-layouts"


def test_slot_layouts_require_admin(client: TestClient) -> None:
    assert_api_error(client.get(URL), resource="admin.auth", action="get", code="ADMIN_AUTH_UNAUTHORIZED", status_code=401)


def test_slot_layouts_lists_the_built_in_layouts_with_their_slots(admin_client: TestClient) -> None:
    items = assert_api_success(admin_client.get(URL), resource="admin.slot_layouts", action="list")["data"]["items"]

    assert [item["key"] for item in items] == [
        "slot_section.hero", "slot_section.piece_banner", "slot_section.feature_split", "slot_section.scroll_story", "slot_section.text", "slot_section.card_row",
        "slot_section.collection_showcase", "slot_section.moving_gallery", "slot_section.scroll_collection", "slot_section.gallery_strip", "slot_section.quote",
        "slot_section.testimonials", "slot_section.faq", "slot_section.link_list", "slot_section.call_to_action",
        "slot_section.contact_visit",
        "slot_section.collections", "slot_section.featured_piece", "slot_section.process", "slot_section.commissions",
        "slot_section.service_overview", "slot_section.process_overview", "slot_section.enquiry_intro",
        "slot_section.home_stage", "slot_section.picture_scenes",
    ]
    assert all(item["slots"] and item["source"] and item["label"] for item in items)


def test_slot_layouts_carry_each_templates_card(admin_client: TestClient) -> None:
    items = assert_api_success(admin_client.get(URL), resource="admin.slot_layouts", action="list")["data"]["items"]
    faq = next(item for item in items if item["key"] == "slot_section.faq")
    assert (faq["job"], faq["item_names"], faq["labels"]["questions.answer"]) == ("information", {"questions": "question"}, "Answer")
    assert faq["page_kinds"] and faq["use_when"] and faq["avoid_when"]
