"""PATCH /pages/{id}: content validation and template changes."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import AdminUser
from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.page_templates import assert_default_content_contract
from tests.support.helpers.cms_pages import RESOURCE, page_url
from tests.support.payloads.cms_pages import (
    create_page,
    page_content,
    page_payload,
    section,
    sections_content,
    seed_page_row,
    sent_parts,
)

SECTIONED = ["home", "contact", "content"]


def _create(client: TestClient, template: str, content: dict[str, object] | None = None) -> dict:
    payload = page_payload("/page", template=template)
    if content is not None:
        payload["content"] = content
    return create_page(client, payload)


def test_patch_page_with_invalid_content_returns_422(admin_client: TestClient) -> None:
    created = _create(admin_client, "content")

    res = admin_client.patch(
        page_url(created["id"]), json={"content": {"schema": "page.sections.v1", "sections": [{"bogus": 1}]}}
    )

    body = assert_api_error(
        res, resource=RESOURCE, action="update", code="ADMIN_PAGE_CONTENT_INVALID", status_code=422
    )
    assert all(d["loc"][:3] == ["body", "content", "sections"] for d in body["error"]["details"])


def test_rejected_content_leaves_page_unchanged(admin_client: TestClient) -> None:
    created = _create(admin_client, "content")

    admin_client.patch(page_url(created["id"]), json={"content": {"bogus": 1}})

    page = admin_client.get(page_url(created["id"])).json()["data"]["page"]
    assert page["content"] == created["content"]


def test_patch_page_without_content_keeps_stored_content_it_would_reject(
    admin_client: TestClient, db: Session
) -> None:
    # Stored content is never re-validated unless the request sends content.
    legacy = {"sections": [{"layout": "centered", "heading": "Old"}]}
    row = seed_page_row(db, "/legacy", title="Legacy", content_json=legacy)

    res = admin_client.patch(page_url(row.id), json={"title": "Renamed", "template": "content"})

    page = assert_api_success(res, resource=RESOURCE, action="update")["data"]["page"]
    assert (page["title"], page["content"]) == ("Renamed", {**legacy, "show_page_header": True})
    db.refresh(row)
    assert row.content_json == legacy


def test_patch_template_among_sectioned_templates_carries_sections_over(
    admin_client: TestClient,
) -> None:
    # Both story templates draw the same built-in text section.
    shared = section('slot_section', 'slot_section.text', {'values': {'body': 'Shared'}})
    created = _create(admin_client, "content", sections_content(shared))

    res = admin_client.patch(page_url(created["id"]), json={"template": "contact"})

    page = assert_api_success(res, resource=RESOURCE, action="update")["data"]["page"]
    assert (page["template"], page["content"]) == ('contact', created['content'])


def test_patch_template_between_content_and_contact_keeps_the_slot_sections(
    admin_client: TestClient,
) -> None:
    # DES-ONE-5: both hold slot sections only, so a template change carries them over.
    created = _create(admin_client, "content")

    res = admin_client.patch(page_url(created["id"]), json={"template": "contact"})

    page = assert_api_success(res, resource=RESOURCE, action="update")["data"]["page"]
    assert page["template"] == "contact"
    assert sent_parts(page["content"]) == sent_parts(created["content"])


@pytest.mark.parametrize(
    ("current", "new"),
    [*[("media", t) for t in SECTIONED], *[(t, "media") for t in SECTIONED]],
)
def test_patch_template_between_media_and_sections_without_content_returns_400(
    admin_client: TestClient, current: str, new: str
) -> None:
    created = _create(admin_client, current)

    res = admin_client.patch(page_url(created["id"]), json={"template": new})

    assert_api_error(
        res,
        resource=RESOURCE,
        action="update",
        code="ADMIN_PAGE_TEMPLATE_CONTENT_REQUIRED",
        status_code=400,
    )


@pytest.mark.parametrize(("current", "new"), [("media", "content"), ("content", "media")])
def test_patch_template_between_media_and_sections_with_content_succeeds(
    admin_client: TestClient, current: str, new: str
) -> None:
    created = _create(admin_client, current)

    res = admin_client.patch(
        page_url(created["id"]), json={"template": new, "content": page_content(new)}
    )

    page = assert_api_success(res, resource=RESOURCE, action="update")["data"]["page"]
    expected = page_content(new)
    if new in {"content", "contact"}:
        expected["show_page_header"] = True
    assert page["template"] == new
    assert (sent_parts(page["content"]) if new != "media" else page["content"]) == (sent_parts(expected) if new != "media" else expected)


@pytest.mark.parametrize(("current", "new"), [("media", "home"), ("contact", "media")])
def test_patch_template_with_empty_content_uses_new_template_default(
    admin_client: TestClient, current: str, new: str
) -> None:
    created = _create(admin_client, current)

    res = admin_client.patch(page_url(created["id"]), json={"template": new, "content": {}})

    page = assert_api_success(res, resource=RESOURCE, action="update")["data"]["page"]
    assert_default_content_contract(new, page["content"])


def test_patch_same_template_without_content_keeps_content(admin_client: TestClient) -> None:
    created = _create(admin_client, "media")

    res = admin_client.patch(page_url(created["id"]), json={"template": "MEDIA"})

    page = assert_api_success(res, resource=RESOURCE, action="update")["data"]["page"]
    assert page["content"] == created["content"]


# Slot sections: owners fill the slots; only operators write the layout.

SLOT_LAYOUT = '<section><h2 data-slot="title" data-kind="text"></h2></section>'


def _slot_page(operator_client: TestClient, db: Session) -> dict:
    section = {"id": "sec_feature", "type": "slot_section", "layout": "slot_section.custom",
               "content": {"source": SLOT_LAYOUT, "css": ":scope { gap: 0 }", "values": {"title": "Hello"}}}
    row = seed_page_row(db, '/story', title='Story', content_json=sections_content(section))
    return operator_client.get(page_url(row.id)).json()['data']['page']


def _with(page: dict, **content: object) -> dict:
    section = page["content"]["sections"][0]
    return {"schema": "page.sections.v1", "sections": [{**section, "content": {**section["content"], **content}}]}


def _owner(operator_client: TestClient, db: Session) -> TestClient:
    db.query(AdminUser).update({AdminUser.is_platform_operator: False})
    db.commit()
    return operator_client


def test_new_words_in_a_legacy_custom_slot_are_not_drawn(operator_client: TestClient, db: Session) -> None:
    page = _slot_page(operator_client, db)
    owner = _owner(operator_client, db)
    res = owner.patch(page_url(page['id']), json={'content': _with(page, values={'title': 'Hello again'})})
    assert_api_error(res, resource=RESOURCE, action='update', code='ADMIN_PAGE_UNDRAWN_CONTENT', status_code=422)


@pytest.mark.parametrize("change", [{"source": "<section><p data-slot=\"title\" data-kind=\"text\"></p></section>"}, {"css": ":scope { gap: 1rem }"}])
def test_an_owner_may_not_change_a_slot_sections_layout(operator_client: TestClient, db: Session, change: dict) -> None:
    page = _slot_page(operator_client, db)
    owner = _owner(operator_client, db)

    res = owner.patch(page_url(page["id"]), json={"content": _with(page, **change)})

    assert_api_error(res, resource=RESOURCE, action="update", code="ADMIN_PAGE_LAYOUT_OPERATOR_ONLY", status_code=403)


def test_an_owner_may_remove_a_slot_section(operator_client: TestClient, db: Session) -> None:
    page = _slot_page(operator_client, db)
    owner = _owner(operator_client, db)

    res = owner.patch(page_url(page["id"]), json={"content": {"schema": "page.sections.v1", "sections": []}})

    assert res.status_code == 200, res.text


def test_operator_cannot_change_an_undrawn_legacy_layout(operator_client: TestClient, db: Session) -> None:
    page = _slot_page(operator_client, db)

    res = operator_client.patch(page_url(page["id"]), json={"content": _with(page, css=":scope { gap: 1rem }")})

    assert_api_error(res, resource=RESOURCE, action='update', code='ADMIN_PAGE_UNDRAWN_CONTENT', status_code=422)


# Built-in layouts: anyone may use them; the server fills in their HTML and CSS.

def _builtin(layout: str, **content: object) -> dict:
    return {"id": "sec_builtin", "type": "slot_section", "layout": layout, "content": {"values": {}, **content}}


def test_an_owner_may_add_a_built_in_layout(admin_client: TestClient) -> None:
    section = _builtin("slot_section.feature_split", values={"title": "Made by hand"})

    page = create_page(admin_client, {**page_payload("/story"), "content": {"schema": "page.sections.v1", "sections": [section]}})

    stored = page["content"]["sections"][0]["content"]
    assert stored["values"] == {"title": "Made by hand"}
    assert stored["source"].startswith('<section class="feature">')


def test_a_built_in_layouts_html_cannot_be_replaced(admin_client: TestClient) -> None:
    section = _builtin("slot_section.feature_split", source='<div data-slot="title" data-kind="text"></div>', css=":scope { gap: 9rem }")

    page = create_page(admin_client, {**page_payload("/story"), "content": {"schema": "page.sections.v1", "sections": [section]}})

    stored = page["content"]["sections"][0]["content"]
    assert stored["source"].startswith('<section class="feature">') and "9rem" not in stored["css"]


def test_switching_layouts_keeps_the_values_that_still_fit(admin_client: TestClient) -> None:
    section = _builtin("slot_section.feature_split", values={"title": "Made by hand", "eyebrow": "Joyce Robins"})
    page = create_page(admin_client, {**page_payload("/story"), "content": {"schema": "page.sections.v1", "sections": [section]}})
    source = page['content']['sections'][0]
    url = page_url(page['id'])
    refused = {**source, 'layout': 'slot_section.text'}
    assert admin_client.patch(url, json={'content': sections_content(refused)}).status_code == 422
    assert admin_client.get(url).json()['data']['page']['content'] == page['content']
    switched = _builtin('slot_section.text', values={'title': source['content']['values']['title']})

    res = admin_client.patch(page_url(page["id"]), json={"content": {"schema": "page.sections.v1", "sections": [switched]}})

    assert res.status_code == 200, res.text
    assert res.json()["data"]["page"]["content"]["sections"][0]["content"]["values"] == {"title": "Made by hand"}


def test_an_owner_may_not_turn_a_built_in_layout_into_a_custom_one(admin_client: TestClient) -> None:
    page = create_page(admin_client, {**page_payload("/story"), "content": {"schema": "page.sections.v1", "sections": [_builtin("slot_section.text")]}})
    custom = {**page["content"]["sections"][0], "layout": "slot_section.custom"}

    res = admin_client.patch(page_url(page["id"]), json={"content": {"schema": "page.sections.v1", "sections": [custom]}})

    assert_api_error(res, resource=RESOURCE, action="update", code="ADMIN_PAGE_LAYOUT_OPERATOR_ONLY", status_code=403)
