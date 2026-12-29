"""POST /pages: content is validated against the template's content model."""

from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.schemas.cms_pages import CmsPageCreate
from app.services.cms_pages._templates import prepare_create_fields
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
    content = sections_content(section("rich_text", "rich_text.default", {"body": "  A quote  "}))

    page = create_page(admin_client, {**page_payload("/quote"), "content": content})

    assert page["content"] == {**content, 'show_page_header': True}


def test_create_media_page_fills_missing_fields_with_defaults(admin_client: TestClient) -> None:
    payload = {**page_payload("/gallery", template="media"), "content": {"source": {"collection": ""}}}

    page = create_page(admin_client, payload)

    assert page["content"]["source"] == {
        "mode": "filtered",
        "media_role": "media_image",
        "collection": "",
    }
    assert page["content"]["page_header"]["heading"] == "Gallery"


def test_create_media_page_converts_legacy_link_shape(admin_client: TestClient) -> None:
    content = {**page_content("media"), "links": [{"label": "Series", "url": "/series"}]}

    page = _legacy_media_fields(admin_client, content)
    assert page["content"]["links"] == [action("Series", "/series")]


def _legacy_media_fields(client, content):
    payload = {**page_payload('/gallery', template='media'), 'content': content}
    assert client.post(URL, json=payload).json()['error']['code'] == 'ADMIN_PAGE_UNDRAWN_CONTENT'
    return prepare_create_fields(CmsPageCreate.model_validate(payload))


def test_create_media_page_drops_empty_links(admin_client: TestClient) -> None:
    content = {**page_content("media"), "links": [action(), action("Series", "/series")]}

    page = _legacy_media_fields(admin_client, content)
    assert page["content"]["links"] == [action("Series", "/series")]


def test_create_custom_page_accepts_any_object(admin_client: TestClient) -> None:
    content = {"sections": [{"bogus": 1}], "free": "form"}

    page = create_page(admin_client, {**page_payload("/free", template="custom"), "content": content})

    assert page["content"] == content


# Slot sections: a layout with slots, compiled and checked on save.

SLOT_LAYOUT = '<section class="feature"><h2 class="fm-heading-2" data-slot="title" data-kind="text"></h2></section>'


def _slot_section(**content: Any) -> dict[str, Any]:
    return section("slot_section", "slot_section.custom", {"source": SLOT_LAYOUT, **content}, id_="sec_feature")


@pytest.mark.parametrize("template", ["home", "content", "contact"])
def test_custom_slots_compile_for_legacy_pages_but_cannot_be_new_sections(operator_client: TestClient, template: str) -> None:
    path = "/" if template == "home" else "/page"
    payload = {**page_payload(path, template=template), "content": sections_content(_slot_section(values={"title": "Hello"}))}

    assert operator_client.post(URL, json=payload).json()['error']['code'] == 'ADMIN_PAGE_UNDRAWN_CONTENT'
    page = prepare_create_fields(CmsPageCreate.model_validate(payload))
    stored = page["content"]["sections"][0]["content"]
    assert stored["values"] == {"title": "Hello"}
    assert stored["slots"] == [{"name": "title", "kind": "text"}]
    assert stored["tree"][0]["tag"] == "section"


def test_a_slot_sections_tree_and_css_are_worked_out_by_the_server(operator_client: TestClient) -> None:
    sent = _slot_section(css=".feature { gap: var(--site-space-3) }", tree=[{"tag": "script", "children": []}], scoped_css="body { display: none }")

    page = prepare_create_fields(CmsPageCreate.model_validate({**page_payload("/page"), "content": sections_content(sent)}))

    stored = page["content"]["sections"][0]["content"]
    assert stored["tree"][0]["tag"] == "section"
    assert stored["scoped_css"] == '[data-slot-section="sec_feature"] .feature { gap: var(--site-space-3) }'


def test_a_slot_section_with_an_unsafe_layout_is_refused(operator_client: TestClient) -> None:
    res = _post_content(operator_client, "content", sections_content(_slot_section(source='<div onclick="x()"></div>')))

    _assert_content_invalid(res, ["body", "content", "sections", 0])
    assert "onclick" in res.json()["error"]["message"]


def test_a_slot_section_with_a_script_link_is_refused(operator_client: TestClient) -> None:
    layout = '<a class="fm-button" data-slot="go" data-kind="link"></a>'
    bad = section("slot_section", "slot_section.custom", {"source": layout, "values": {"go": action("Go", "javascript:alert(1)")}}, id_="sec_a")

    res = _post_content(operator_client, "content", sections_content(bad))

    _assert_content_invalid(res, ["body", "content", "sections", 0])
    assert "must go to a page" in res.json()["error"]["message"]


def test_a_refused_section_is_named_by_its_number_and_template(operator_client: TestClient) -> None:
    empty_link = section("slot_section", "slot_section.call_to_action", {"values": {"action": action("Get in touch", "")}}, id_="sec_a")

    res = _post_content(operator_client, "content", sections_content(empty_link))

    message = res.json()["error"]["message"]
    assert message == "The page was not saved. Section 1 (Call to action): Button: the link needs an address: a page of the site, a website, an email or a phone"


def test_only_an_operator_may_add_a_slot_section(admin_client: TestClient) -> None:
    res = _post_content(admin_client, "content", sections_content(_slot_section(values={"title": "Hello"})))

    assert_api_error(res, resource=RESOURCE, action="create", code="ADMIN_PAGE_LAYOUT_OPERATOR_ONLY", status_code=403)
