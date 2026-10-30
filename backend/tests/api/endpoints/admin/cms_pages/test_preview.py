from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.api import assert_api_error, assert_api_success
from tests.support.helpers.cms_pages import MISSING_ID, RESOURCE, page_url
from tests.support.payloads.cms_pages import create_page, page_payload

STORY = {
    "schema": "page.sections.v1",
    "sections": [{"id": "sec_story", "type": "slot_section", "layout": "slot_section.feature_split",
                  "settings": {"variant": "photo_right"}, "content": {"values": {"title": "Why tagua"}}}],
}


def _preview_url(page_id: int) -> str:
    return f"{page_url(page_id)}/preview"


def test_preview_returns_the_page_with_the_content_ready_to_draw(operator_client: TestClient) -> None:
    created = create_page(operator_client, page_payload("/about"))

    res = operator_client.post(_preview_url(created["id"]), json={"content": STORY})

    page = assert_api_success(res, resource=RESOURCE, action="preview")["data"]["page"]
    section = page["content"]["sections"][0]
    assert section["content"]["values"] == {"title": "Why tagua"}
    assert section["content"]["tree"] and section["content"]["scoped_css"]


def test_preview_saves_nothing(operator_client: TestClient) -> None:
    created = create_page(operator_client, page_payload("/about"))

    operator_client.post(_preview_url(created["id"]), json={"content": STORY})

    saved = operator_client.get(page_url(created["id"])).json()["data"]["page"]
    assert saved["content"] == created["content"]


def test_preview_refuses_content_a_save_would_refuse(operator_client: TestClient) -> None:
    created = create_page(operator_client, page_payload("/about"))
    bad = {"schema": "page.sections.v1", "sections": [{**STORY["sections"][0], "content": {"values": {"title": "x" * 301}}}]}

    res = operator_client.post(_preview_url(created["id"]), json={"content": bad})

    assert res.status_code == 422


def test_preview_of_a_missing_page_is_not_found(operator_client: TestClient) -> None:
    res = operator_client.post(_preview_url(MISSING_ID), json={"content": STORY})

    assert_api_error(res, resource=RESOURCE, action="preview", code="ADMIN_PAGE_NOT_FOUND", status_code=404)


def test_preview_requires_login(client: TestClient) -> None:
    assert client.post(_preview_url(1), json={"content": STORY}).status_code == 401
