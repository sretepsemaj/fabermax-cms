"""DES-HOM-4: a Home with a words section is saved under the story rules; nothing else changes."""
from __future__ import annotations

import pytest

from app.services.cms_pages._draw_policy import words_only_home
from tests.services.cms_pages.test_draw_policy import (
    LINK,
    PHOTO,
    URL,
    design,
    payload,
    slot,
)
from tests.support.payloads.cms_pages import create_page

INVITE = {"label": "Request an invite", "href": "mailto:owner@example.test?subject=Invite", "target_type": "external_url", "page_id": None}


def test_a_words_only_home_saves_story_sections_an_email_button_and_a_hidden_title(db, operator_client):
    design(db)
    data = payload("home", slot("text", {"title": "A website you own", "body": "Words."}, id="pitch"),
                   slot("call_to_action", {"title": "Ready?", "text": "Ask us.", "action": INVITE}, id="ask"))
    data["content"]["show_page_header"] = False
    page = create_page(operator_client, data)
    assert page["template"] == "home" and page["content"]["show_page_header"] is False
    assert [s["layout"] for s in page["content"]["sections"]] == ["slot_section.text", "slot_section.call_to_action"]
    assert page["content"]["sections"][1]["content"]["values"]["action"]["href"] == INVITE["href"]


@pytest.mark.parametrize("extra", [
    slot("gallery_strip", {"photos": [{"photo": PHOTO}]}, id="strip"),
    slot("doorways", {"doors": [{"photo": PHOTO, "title": "Door", "action": LINK}]}, id="doors"),
])
def test_a_words_only_home_cannot_also_hold_home_pictures(db, operator_client, extra):
    design(db)
    response = operator_client.post(URL, json=payload("home", slot("text", {"body": "Words."}), extra))
    assert response.status_code == 422, response.text


def test_a_picture_home_still_follows_the_home_rules(db, operator_client):
    design(db)
    data = payload("home", slot("call_to_action", {"action": LINK}))
    data["content"]["show_page_header"] = False
    assert operator_client.post(URL, json=data).status_code == 422
    assert operator_client.post(URL, json=payload("home", slot("call_to_action", {"action": INVITE}))).status_code == 422


def test_only_a_words_section_makes_a_words_only_home():
    assert words_only_home({"sections": [slot("text", {"body": "Words."})]})
    assert not words_only_home({"sections": [slot("call_to_action", {"action": LINK})]})
    assert not words_only_home({"sections": [{"type": "text", "layout": "slot_section.text"}]})
    assert not words_only_home(None) and not words_only_home({"sections": "text"})
