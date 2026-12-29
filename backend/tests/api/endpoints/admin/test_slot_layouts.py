from __future__ import annotations

from typing import get_args, get_type_hints

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.cms.design_families import DESIGN_FAMILIES
from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.cms.starters import DEFAULT_STARTER, STARTERS, StyleLook
from app.schemas.page_content import ContentPageContent, HomePageContent
from app.schemas.page_content.media import MediaPageDisplay
from app.schemas.page_content.slot_section import SlotLayoutKey, SlotSection
from tests.support.api import assert_api_error, assert_api_success
from tests.support.helpers.cms_pages import RESOURCE, page_url
from tests.support.payloads.cms_pages import (
    action,
    sections_content,
    seed_page_row,
)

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
        "slot_section.picture_scenes", "slot_section.doorways",
    ]
    assert all(item["slots"] and item["source"] and item["label"] for item in items)


def test_slot_layouts_carry_each_templates_card(admin_client: TestClient) -> None:
    items = assert_api_success(admin_client.get(URL), resource="admin.slot_layouts", action="list")["data"]["items"]
    faq = next(item for item in items if item["key"] == "slot_section.faq")
    assert (faq["job"], faq["item_names"], faq["labels"]["questions.answer"]) == ("information", {"questions": "question"}, "Answer")
    assert faq["page_kinds"] and faq["use_when"] and faq["avoid_when"]


def test_des_old_1_removed_look_keeps_saved_sections_valid(admin_client: TestClient, db) -> None:
    """DES-OLD-1: reject the retired look; populated Classic sections still save and read."""
    removed = "slot_section.home_stage"
    items = assert_api_success(admin_client.get(URL), resource="admin.slot_layouts", action="list")["data"]["items"]
    assert removed not in BUILTIN_LAYOUTS
    assert removed not in get_args(SlotLayoutKey)
    assert [item["key"] for item in items] == list(BUILTIN_LAYOUTS)
    assert "picture_first" not in DESIGN_FAMILIES
    assert "picture_first" not in STARTERS
    assert DEFAULT_STARTER == "gallery_flow"
    recipes = {page.path: page for page in STARTERS["gallery_flow"].pages}
    assert recipes["/"].sections[0].layout == "slot_section.scroll_collection"
    assert recipes["/about"].sections[0].layout == "slot_section.picture_scenes"
    with pytest.raises(ValidationError):
        SlotSection.model_validate({"id": "retired", "type": "slot_section", "layout": removed,
                                    "content": {"values": {}}})
    choices = ("grid", "drawer", "flow")
    assert get_args(MediaPageDisplay.model_fields["layout_variant"].annotation) == choices
    assert get_args(get_type_hints(StyleLook)["store"]) == choices
    for choice in choices:
        assert MediaPageDisplay(layout_variant=choice).layout_variant == choice
    with pytest.raises(ValidationError):
        MediaPageDisplay.model_validate({"layout_variant": "scenes"})

    link = action("See work", "/pastels")
    scene = {"number": "01", "heading": "Saved heading", "body": "Saved body",
             "image": {"source": "path", "path": "/media/test.webp", "alt": "Saved picture"}, "link": link}
    pieces = {"collection": "pastels", "category": None, "limit": 8}
    for model, template, path, layout, values in (
        (ContentPageContent, "content", "/about", "slot_section.picture_scenes", {"title": "About", "sections": [scene]}),
        (HomePageContent, "home", "/", "slot_section.scroll_collection", {"title": "Work", "pieces": pieces, "action": link}),
    ):
        content = sections_content({"id": "retained", "type": "slot_section", "layout": layout,
                                    "settings": {}, "content": {"values": values}})
        validated = model.model_validate(content).model_dump(by_alias=True)
        assert model.model_validate(validated).model_dump(by_alias=True) == validated
        row = seed_page_row(db, path, title='Existing page', template=template, content_json=validated)
        created = admin_client.get(page_url(row.id)).json()['data']['page']
        saved = created["content"]
        response = admin_client.patch(page_url(created["id"]), json={"content": saved})
        updated = assert_api_success(response, resource=RESOURCE, action="update")["data"]["page"]
        reread = assert_api_success(admin_client.get(page_url(created["id"])), resource=RESOURCE, action="get")["data"]["page"]
        assert updated["content"] == reread["content"] == saved == validated
        section = reread["content"]["sections"][0]
        assert section["layout"] == layout
        compiled = section["content"]
        assert compiled["source"] and compiled["slots"] and compiled["tree"]
        assert compiled["values"]["title"] == values["title"]
        if template == "content":
            part = compiled["values"]["sections"][0]
            for key in ("number", "heading", "body"):
                assert part[key] == scene[key]
            for key, value in scene["image"].items():
                assert part["image"][key] == value
            for key, value in link.items():
                assert part["link"][key] == value
        else:
            for key, value in pieces.items():
                assert compiled["values"]["pieces"][key] == value
            for key, value in link.items():
                assert compiled["values"]["action"][key] == value
