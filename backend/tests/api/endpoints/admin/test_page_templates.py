from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app.schemas.page_content import (
    ContactPageContent,
    ContentPageContent,
    HomePageContent,
    MediaPageContent,
)
from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.page_templates import (
    TEMPLATE_VALUES,
    assert_page_template_contract,
)

URL = "/api/admin/v1/page-templates"
RESOURCE = "admin.page_templates"


def _list_templates(client: TestClient) -> list[dict[str, Any]]:
    body = assert_api_success(client.get(URL), resource=RESOURCE, action="list")
    return body["data"]["items"]


@pytest.mark.parametrize("path", [URL, f"{URL}/home"], ids=["list", "get"])
def test_page_template_routes_require_admin(client: TestClient, path: str) -> None:
    res = client.get(path)

    assert_api_error(
        res,
        resource="admin.auth",
        action="get",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )


def test_list_page_templates_returns_items(admin_client: TestClient) -> None:
    res = admin_client.get(URL)

    body = assert_api_success(res, resource=RESOURCE, action="list")
    data = body["data"]
    assert set(data.keys()) == {"items"}
    assert body["meta"]["count"] == len(data["items"])
    for template in data["items"]:
        assert_page_template_contract(template)


def test_list_page_templates_returns_every_template(admin_client: TestClient) -> None:
    templates = _list_templates(admin_client)

    values = [template["value"] for template in templates]
    assert sorted(values) == sorted(TEMPLATE_VALUES)


@pytest.mark.parametrize("value", sorted(TEMPLATE_VALUES))
def test_get_page_template_returns_template(admin_client: TestClient, value: str) -> None:
    listed = {t["value"]: t for t in _list_templates(admin_client)}

    res = admin_client.get(f"{URL}/{value}")

    body = assert_api_success(res, resource=RESOURCE, action="get")
    assert set(body["data"].keys()) == {"template"}
    template = body["data"]["template"]
    assert_page_template_contract(template)
    assert template == listed[value]


def test_get_page_template_ignores_case(admin_client: TestClient) -> None:
    res = admin_client.get(f"{URL}/HOME")

    template = assert_api_success(res, resource=RESOURCE, action="get")["data"]["template"]
    assert template["value"] == "home"


def test_get_unknown_page_template_returns_404(admin_client: TestClient) -> None:
    res = admin_client.get(f"{URL}/missing-template")

    assert_api_error(
        res,
        resource=RESOURCE,
        action="get",
        code="ADMIN_PAGE_TEMPLATE_NOT_FOUND",
        status_code=404,
    )


@pytest.mark.parametrize(
    ("value", "model"),
    [
        ("home", HomePageContent),
        ("contact", ContactPageContent),
        ("content", ContentPageContent),
        ("media", MediaPageContent),
    ],
)
def test_get_page_template_returns_content_schema_of_its_model(
    admin_client: TestClient, value: str, model: type[BaseModel]
) -> None:
    res = admin_client.get(f"{URL}/{value}")

    template = assert_api_success(res, resource=RESOURCE, action="get")["data"]["template"]
    assert template["content_schema"] == model.model_json_schema(by_alias=True)


def test_custom_page_template_schema_accepts_any_object(admin_client: TestClient) -> None:
    res = admin_client.get(f"{URL}/custom")

    schema = assert_api_success(res, resource=RESOURCE, action="get")["data"]["template"][
        "content_schema"
    ]
    assert schema["type"] == "object"
    assert schema["additionalProperties"] is True


@pytest.mark.parametrize(
    ("value", "section_types"),
    [
        # Every sectioned page also takes a slot section (a layout with slots).
        ("home", {"hero", "image_link_text", "slot_section"}),
        ("contact", {"contact_intro", "contact_details", "contact_form_block", "slot_section"}),
        ("content", {"content_hero", "rich_text", "image_link_text", "thumbnail_grid", "slot_section"}),
    ],
)
def test_section_template_schema_lists_only_its_section_types(
    admin_client: TestClient, value: str, section_types: set[str]
) -> None:
    res = admin_client.get(f"{URL}/{value}")

    schema = assert_api_success(res, resource=RESOURCE, action="get")["data"]["template"][
        "content_schema"
    ]
    mapping = schema["properties"]["sections"]["items"]["discriminator"]["mapping"]
    assert set(mapping) == section_types
