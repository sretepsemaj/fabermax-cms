from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.cms_pages import (
    assert_page_data,
)
from tests.support.contracts.page_templates import (
    TEMPLATE_VALUES,
    assert_default_content_contract,
)
from tests.support.helpers.cms_pages import (
    MISSING_ID,
    RESOURCE,
    assert_page_not_found,
    page_url,
)
from tests.support.payloads.cms_pages import (
    PAGE_HIDE_UPDATE,
    create_page,
    page_payload,
)


def test_patch_page_returns_updated_page(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/hidden"))

    res = admin_client.patch(page_url(created["id"]), json=PAGE_HIDE_UPDATE)

    body = assert_api_success(res, resource=RESOURCE, action="update")
    page = assert_page_data(body["data"])
    assert page["id"] == created["id"]
    for key, expected in PAGE_HIDE_UPDATE.items():
        assert page[key] == expected, key


def test_patch_page_keeps_fields_not_sent(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/about"))

    res = admin_client.patch(page_url(created["id"]), json={"title": "Renamed"})

    page = assert_api_success(res, resource=RESOURCE, action="update")["data"]["page"]
    unchanged = {k: v for k, v in created.items() if k not in {"title", "updated_at"}}
    assert {k: page[k] for k in unchanged} == unchanged


def test_patch_page_persists(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/about"))
    admin_client.patch(page_url(created["id"]), json=PAGE_HIDE_UPDATE)

    res = admin_client.get(page_url(created["id"]))

    page = assert_api_success(res, resource=RESOURCE, action="get")["data"]["page"]
    for key, expected in PAGE_HIDE_UPDATE.items():
        assert page[key] == expected, key


def test_patch_page_normalizes_new_path(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/about"))

    res = admin_client.patch(page_url(created["id"]), json={"path": "team/"})

    page = assert_api_success(res, resource=RESOURCE, action="update")["data"]["page"]
    assert page["path"] == "/team"


def test_patch_page_to_its_own_path_succeeds(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/about"))

    res = admin_client.patch(page_url(created["id"]), json={"path": "/about"})

    assert_api_success(res, resource=RESOURCE, action="update")


def test_patch_page_to_another_pages_path_returns_409(admin_client: TestClient) -> None:
    create_page(admin_client, page_payload("/taken"))
    created = create_page(admin_client, page_payload("/about"))

    res = admin_client.patch(page_url(created["id"]), json={"path": "/taken"})

    assert_api_error(
        res, resource=RESOURCE, action="update", code="ADMIN_PAGE_PATH_EXISTS", status_code=409
    )


def test_patch_page_to_reserved_path_returns_400(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/about"))

    res = admin_client.patch(page_url(created["id"]), json={"path": "/admin"})

    assert res.status_code == 400, res.text


def test_patch_non_home_page_to_root_returns_400(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/about"))

    res = admin_client.patch(page_url(created["id"]), json={"path": "/"})

    assert res.status_code == 400, res.text


def test_patch_root_page_to_non_home_template_returns_400(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/", template="home"))

    res = admin_client.patch(page_url(created["id"]), json={"template": "content", "content": {}})

    assert_api_error(
        res, resource=RESOURCE, action="update", code="ADMIN_PAGE_ROOT_RESERVED", status_code=400
    )


def test_rejected_root_template_change_keeps_home_page(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/", template="home"))

    admin_client.patch(page_url(created["id"]), json={"template": "content", "content": {}})

    res = admin_client.get(page_url(created["id"]))
    page = assert_api_success(res, resource=RESOURCE, action="get")["data"]["page"]
    assert (page["path"], page["template"]) == ("/", "home")


def test_patch_template_of_non_root_page_succeeds(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/about"))

    res = admin_client.patch(page_url(created["id"]), json={"template": "contact", "content": {}})

    page = assert_api_success(res, resource=RESOURCE, action="update")["data"]["page"]
    assert (page["path"], page["template"]) == ("/about", "contact")


def test_patch_root_page_content_only_succeeds(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/", template="home"))

    res = admin_client.patch(page_url(created["id"]), json={"content": None})

    page = assert_api_success(res, resource=RESOURCE, action="update")["data"]["page"]
    assert (page["path"], page["template"]) == ("/", "home")


def test_patch_page_with_unknown_template_returns_422(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/about"))

    res = admin_client.patch(page_url(created["id"]), json={"template": "nope"})

    body = assert_api_error(
        res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422
    )
    assert body["error"]["details"][0]["loc"] == ["body", "template"]


NON_NULL_FIELDS = ["title", "path", "template", "published", "show_in_nav"]


@pytest.mark.parametrize("field", NON_NULL_FIELDS)
def test_patch_page_with_null_required_field_returns_422(
    admin_client: TestClient, field: str
) -> None:
    created = create_page(admin_client, page_payload("/about"))

    res = admin_client.patch(page_url(created["id"]), json={field: None})

    assert res.status_code == 422, res.text


@pytest.mark.parametrize("field", NON_NULL_FIELDS)
def test_rejected_null_required_field_leaves_page_unchanged(
    admin_client: TestClient, field: str
) -> None:
    created = create_page(admin_client, page_payload("/about"))

    admin_client.patch(page_url(created["id"]), json={field: None})

    res = admin_client.get(page_url(created["id"]))
    page = assert_api_success(res, resource=RESOURCE, action="get")["data"]["page"]
    assert page[field] == created[field]


@pytest.mark.parametrize("template", sorted(TEMPLATE_VALUES))
@pytest.mark.parametrize("content", [None, {}], ids=["null", "empty"])
def test_patch_page_with_null_or_empty_content_resets_to_template_default(
    admin_client: TestClient, template: str, content: dict[str, object] | None
) -> None:
    created = create_page(admin_client, page_payload("/page", template=template))

    res = admin_client.patch(page_url(created["id"]), json={"content": content})

    page = assert_api_success(res, resource=RESOURCE, action="update")["data"]["page"]
    assert_default_content_contract(template, page["content"])


def test_patch_unknown_page_returns_404(admin_client: TestClient) -> None:
    res = admin_client.patch(page_url(MISSING_ID), json={"title": "Nope"})

    assert_page_not_found(res, "update")


def test_patch_page_rejects_misspelled_field(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/about"))

    res = admin_client.patch(page_url(created["id"]), json={"pubished": False})

    assert_api_error(
        res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422
    )


def test_patch_page_moves_it_under_another_page(admin_client: TestClient) -> None:
    jewelry = create_page(admin_client, page_payload("/jewelry"))
    earrings = create_page(admin_client, page_payload("/earrings"))

    res = admin_client.patch(page_url(earrings["id"]), json={"nav_parent_id": jewelry["id"]})

    assert assert_api_success(res, resource=RESOURCE, action="update")["data"]["page"]["nav_parent_id"] == jewelry["id"]


def test_patch_page_with_null_parent_moves_it_back_to_the_top(admin_client: TestClient) -> None:
    jewelry = create_page(admin_client, page_payload("/jewelry"))
    earrings = create_page(admin_client, {**page_payload("/earrings"), "nav_parent_id": jewelry["id"]})

    res = admin_client.patch(page_url(earrings["id"]), json={"nav_parent_id": None})

    assert assert_api_success(res, resource=RESOURCE, action="update")["data"]["page"]["nav_parent_id"] is None


def test_patch_page_under_itself_returns_422(admin_client: TestClient) -> None:
    jewelry = create_page(admin_client, page_payload("/jewelry"))

    res = admin_client.patch(page_url(jewelry["id"]), json={"nav_parent_id": jewelry["id"]})

    assert_api_error(res, resource=RESOURCE, action="update", code="ADMIN_PAGE_NAV_PARENT_SELF", status_code=422)


def test_patch_page_with_pages_under_it_cannot_move_under_another(admin_client: TestClient) -> None:
    jewelry = create_page(admin_client, page_payload("/jewelry"))
    create_page(admin_client, {**page_payload("/earrings"), "nav_parent_id": jewelry["id"]})
    shop = create_page(admin_client, page_payload("/shop"))

    res = admin_client.patch(page_url(jewelry["id"]), json={"nav_parent_id": shop["id"]})

    assert_api_error(res, resource=RESOURCE, action="update", code="ADMIN_PAGE_NAV_TOO_DEEP", status_code=422)
