"""POST /pages: content is validated against the template's content model."""

from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.support.api import assert_api_error
from tests.support.helpers.cms_pages import RESOURCE, URL
from tests.support.payloads.cms_pages import (
    action,
    create_page,
    page_content,
    page_payload,
    section,
    sections_content,
)


def _post_content(client: TestClient, template: str, content: dict[str, Any]):
    return client.post(URL, json={**page_payload("/page", template=template), "content": content})


def _assert_content_invalid(res: Any, loc_start: list[str | int]) -> None:
    body = assert_api_error(
        res,
        resource=RESOURCE,
        action="create",
        code="ADMIN_PAGE_CONTENT_INVALID",
        status_code=422,
    )
    locs = [detail["loc"] for detail in body["error"]["details"]]
    assert any(loc[: len(loc_start)] == loc_start for loc in locs), locs


@pytest.mark.parametrize(
    ("template", "content", "loc_start"),
    [
        pytest.param(
            "content",
            {"sections": [{"bogus": 1}]},
            ["body", "content", "schema"],
            id="section-without-type",
        ),
        pytest.param(
            "content",
            sections_content(section("hero", "hero.centered", {})),
            ["body", "content", "sections", 0],
            id="section-type-of-another-template",
        ),
        pytest.param(
            "contact",
            sections_content(section("contact_details", "contact_details.middle", {})),
            ["body", "content", "sections", 0, "contact_details", "layout"],
            id="unknown-layout",
        ),
        pytest.param(
            "content",
            sections_content(section("rich_text", "rich_text.default", {"headng": "Typo"})),
            ["body", "content", "sections", 0, "rich_text", "content", "headng"],
            id="misspelled-section-field",
        ),
        pytest.param(
            "home",
            sections_content(
                section("hero", "hero.centered", {"primary_action": {**action(), "target_type": "mail"}})
            ),
            ["body", "content", "sections", 0, "hero", "content", "primary_action", "target_type"],
            id="unknown-action-target",
        ),
        pytest.param(
            "home",
            {"schema": "page.sections.v2", "sections": []},
            ["body", "content", "schema"],
            id="unknown-sections-schema",
        ),
        pytest.param(
            "media",
            {**page_content("media"), "source": {"mode": "random"}},
            ["body", "content", "source", "mode"],
            id="media-unknown-mode",
        ),
        pytest.param(
            "media",
            {**page_content("media"), "source": {"media_role": "nope"}},
            ["body", "content", "source", "media_role"],
            id="media-unknown-role",
        ),
        pytest.param(
            "media",
            {**page_content("media"), "extra": True},
            ["body", "content", "extra"],
            id="media-unknown-field",
        ),
    ],
)
def test_create_page_with_invalid_content_returns_422(
    admin_client: TestClient, template: str, content: dict[str, Any], loc_start: list[str | int]
) -> None:
    res = _post_content(admin_client, template, content)

    _assert_content_invalid(res, loc_start)


def test_create_page_with_invalid_content_stores_nothing(admin_client: TestClient) -> None:
    _post_content(admin_client, "content", {"sections": [{"bogus": 1}]})

    assert admin_client.get(URL).json()["data"]["items"] == []


def test_create_page_with_too_many_thumbnails_returns_422(admin_client: TestClient) -> None:
    thumbnail = {"image": {"source": "path", "path": "/a.webp"}}
    grid = section("thumbnail_grid", "thumbnail_grid.grid", {"thumbnails": [thumbnail] * 11})

    res = _post_content(admin_client, "content", sections_content(grid))

    _assert_content_invalid(
        res, ["body", "content", "sections", 0, "thumbnail_grid", "content", "thumbnails"]
    )


def test_create_page_keeps_section_fields_not_sent(admin_client: TestClient) -> None:
    # Only the submitted keys are stored; the model's defaults are not added.
    content = sections_content(section("hero", "hero.statement", {"quote": "  A quote  "}))

    page = create_page(admin_client, {**page_payload("/", template="home"), "content": content})

    assert page["content"] == content


def test_create_media_page_fills_missing_fields_with_defaults(admin_client: TestClient) -> None:
    payload = {**page_payload("/gallery", template="media"), "content": {"source": {"collection": "work"}}}

    page = create_page(admin_client, payload)

    assert page["content"]["source"] == {
        "mode": "filtered",
        "media_role": "media_image",
        "collection": "work",
    }
    assert page["content"]["page_header"]["heading"] == "Gallery"


def test_create_media_page_converts_legacy_link_shape(admin_client: TestClient) -> None:
    content = {**page_content("media"), "links": [{"label": "Series", "url": "/series"}]}

    page = create_page(admin_client, {**page_payload("/gallery", template="media"), "content": content})

    assert page["content"]["links"] == [action("Series", "/series")]


def test_create_media_page_drops_empty_links(admin_client: TestClient) -> None:
    content = {**page_content("media"), "links": [action(), action("Series", "/series")]}

    page = create_page(admin_client, {**page_payload("/gallery", template="media"), "content": content})

    assert page["content"]["links"] == [action("Series", "/series")]


def test_create_custom_page_accepts_any_object(admin_client: TestClient) -> None:
    content = {"sections": [{"bogus": 1}], "free": "form"}

    page = create_page(admin_client, {**page_payload("/free", template="custom"), "content": content})

    assert page["content"] == content
