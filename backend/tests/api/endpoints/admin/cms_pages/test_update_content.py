"""PATCH /pages/{id}: content validation and template changes."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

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
    assert (page["title"], page["content"]) == ("Renamed", legacy)


def test_patch_template_among_sectioned_templates_carries_sections_over(
    admin_client: TestClient,
) -> None:
    # image_link_text exists in both Home and Content.
    shared = section("image_link_text", "image_link_text.image_right", {"heading": "Shared"})
    created = _create(admin_client, "content", sections_content(shared))

    res = admin_client.patch(page_url(created["id"]), json={"template": "home"})

    page = assert_api_success(res, resource=RESOURCE, action="update")["data"]["page"]
    assert (page["template"], page["content"]) == ("home", sections_content(shared))


def test_patch_template_with_sections_the_new_template_lacks_returns_422(
    admin_client: TestClient,
) -> None:
    created = _create(admin_client, "content")

    res = admin_client.patch(page_url(created["id"]), json={"template": "contact"})

    assert_api_error(
        res, resource=RESOURCE, action="update", code="ADMIN_PAGE_CONTENT_INVALID", status_code=422
    )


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
    assert (page["template"], page["content"]) == (new, page_content(new))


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
