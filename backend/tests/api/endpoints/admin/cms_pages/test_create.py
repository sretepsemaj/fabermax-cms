from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app
from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.cms_pages import (
    assert_page_data,
    assert_page_list_data,
)
from tests.support.contracts.page_templates import (
    TEMPLATE_VALUES,
    assert_default_content_contract,
)
from tests.support.helpers.cms_pages import (
    RESOURCE,
    URL,
    page_url,
)
from tests.support.payloads.cms_pages import (
    create_page,
    page_content,
    page_payload,
    sent_parts,
)


def test_anonymous_create_page_stores_nothing(admin_client: TestClient) -> None:
    TestClient(app).post(URL, json=page_payload("/anon"))

    res = admin_client.get(URL)

    assert assert_page_list_data(res.json()) == []


def test_create_page_returns_201_with_page(admin_client: TestClient) -> None:
    payload = page_payload("/about", title="About")

    res = admin_client.post(URL, json=payload)

    body = assert_api_success(res, resource=RESOURCE, action="create", status_code=201)
    page = assert_page_data(body["data"])
    for key, expected in payload.items():
        if key == "content":
            assert sent_parts(page[key]) == sent_parts({**expected, "show_page_header": True})
            continue
        assert page[key] == expected, key


def test_create_page_persists(admin_client: TestClient) -> None:
    created = create_page(admin_client, page_payload("/about"))

    res = admin_client.get(page_url(created["id"]))

    page = assert_api_success(res, resource=RESOURCE, action="get")["data"]["page"]
    # Detail includes private review state; ordinary creation remains unmarked.
    assert page == {**created, "seo_unchecked": False}


def test_create_page_defaults_to_unpublished(admin_client: TestClient) -> None:
    res = admin_client.post(URL, json={"title": "Draft", "path": "/draft", "template": "content"})

    page = assert_api_success(res, resource=RESOURCE, action="create", status_code=201)
    assert page["data"]["page"]["published"] is False
    assert page["data"]["page"]["show_in_nav"] is False


@pytest.mark.parametrize(
    ("raw_path", "stored_path"),
    [
        pytest.param("about", "/about", id="adds-leading-slash"),
        pytest.param("/about/", "/about", id="drops-trailing-slash"),
        pytest.param("//team///people/", "/team/people", id="collapses-slashes"),
        pytest.param("  /about  ", "/about", id="strips-spaces"),
    ],
)
def test_create_page_normalizes_path(
    admin_client: TestClient, raw_path: str, stored_path: str
) -> None:
    page = create_page(admin_client, page_payload(raw_path))

    assert page["path"] == stored_path


def test_create_page_lowercases_template(admin_client: TestClient) -> None:
    page = create_page(admin_client, page_payload("/about", template="  Content "))

    assert page["template"] == "content"


@pytest.mark.parametrize("template", sorted(TEMPLATE_VALUES))
def test_create_page_accepts_every_listed_template(
    admin_client: TestClient, template: str
) -> None:
    res = admin_client.post(URL, json=page_payload("/page", template=template))

    assert_api_success(res, resource=RESOURCE, action="create", status_code=201)


# DES-ONE-5: the unchecked `custom` template is gone like any unknown one.
@pytest.mark.parametrize("template", ["not-a-template", "custom"])
def test_create_page_with_unknown_template_returns_422(admin_client: TestClient, template: str) -> None:
    res = admin_client.post(URL, json=page_payload("/about", template=template))

    body = assert_api_error(
        res, resource=RESOURCE, action="create", code="VALIDATION_ERROR", status_code=422
    )
    assert body["error"]["details"][0]["loc"] == ["body", "template"]


def test_create_page_with_duplicate_path_returns_409(admin_client: TestClient) -> None:
    create_page(admin_client, page_payload("/about"))

    res = admin_client.post(URL, json=page_payload("/about"))

    assert_api_error(
        res, resource=RESOURCE, action="create", code="ADMIN_PAGE_PATH_EXISTS", status_code=409
    )


def test_create_page_with_duplicate_path_after_normalizing_returns_409(
    admin_client: TestClient,
) -> None:
    create_page(admin_client, page_payload("/about"))

    res = admin_client.post(URL, json=page_payload("about/"))

    assert_api_error(
        res, resource=RESOURCE, action="create", code="ADMIN_PAGE_PATH_EXISTS", status_code=409
    )


@pytest.mark.parametrize(
    "path",
    ["/media", "/admin", "/admin/pages", "/api", "/api/public/v1/pages", "/login", "/signup", "/signup/step-2"],
)
def test_create_page_on_reserved_path_returns_400(admin_client: TestClient, path: str) -> None:
    res = admin_client.post(URL, json=page_payload(path))

    assert res.status_code == 400, res.text


def test_create_page_on_path_sharing_reserved_prefix_text_succeeds(
    admin_client: TestClient,
) -> None:
    res = admin_client.post(URL, json=page_payload("/administration"))

    assert_api_success(res, resource=RESOURCE, action="create", status_code=201)


def test_create_non_home_page_at_root_returns_400(admin_client: TestClient) -> None:
    res = admin_client.post(URL, json=page_payload("/", template="content"))

    assert res.status_code == 400, res.text


def test_create_home_page_at_root_succeeds(admin_client: TestClient) -> None:
    page = create_page(admin_client, page_payload("/", template="home"))

    assert page["path"] == "/"


def test_create_page_without_title_returns_422(admin_client: TestClient) -> None:
    payload = page_payload("/about")
    del payload["title"]

    res = admin_client.post(URL, json=payload)

    assert res.status_code == 422, res.text


def test_create_page_with_empty_title_returns_422(admin_client: TestClient) -> None:
    res = admin_client.post(URL, json=page_payload("/about", title=""))

    assert res.status_code == 422, res.text


def test_create_page_with_too_long_seo_title_returns_422(admin_client: TestClient) -> None:
    payload = {**page_payload("/about"), "seo_title": "x" * 71}

    res = admin_client.post(URL, json=payload)

    assert res.status_code == 422, res.text


def test_create_page_path_error_uses_envelope(admin_client: TestClient) -> None:
    create_page(admin_client, page_payload("/about"))

    res = admin_client.post(URL, json=page_payload("/about"))

    assert_api_error(
        res, resource=RESOURCE, action="create", code="ADMIN_PAGE_PATH_EXISTS", status_code=409
    )


@pytest.mark.parametrize("template", sorted(TEMPLATE_VALUES))
@pytest.mark.parametrize("content", [None, {}], ids=["omitted", "empty"])
def test_create_page_without_content_fills_template_default(
    admin_client: TestClient, template: str, content: dict[str, object] | None
) -> None:
    payload = page_payload("/page", template=template)
    if content is None:
        del payload["content"]
    else:
        payload["content"] = content

    page = create_page(admin_client, payload)

    assert_default_content_contract(template, page["content"])


@pytest.mark.parametrize("template", sorted(TEMPLATE_VALUES))
def test_create_page_stores_valid_content_unchanged(
    admin_client: TestClient, template: str
) -> None:
    content = page_content(template, "Kept")

    page = create_page(admin_client, {**page_payload("/page", template=template), "content": content})

    expected = {**content, "show_page_header": True} if template in {"content", "contact"} else content
    if template == "media":
        assert page["content"] == expected
    else:
        # Built-in slots also carry server-compiled layout metadata.
        assert sent_parts(page["content"]) == sent_parts(expected)


def test_create_page_rejects_misspelled_field(admin_client: TestClient) -> None:
    payload = {**page_payload("/about"), "pubished": True}

    res = admin_client.post(URL, json=payload)

    body = assert_api_error(
        res, resource=RESOURCE, action="create", code="VALIDATION_ERROR", status_code=422
    )
    assert body["error"]["details"][0]["loc"] == ["body", "pubished"]


def test_create_page_under_another_page_in_the_menu(admin_client: TestClient) -> None:
    jewelry = create_page(admin_client, page_payload("/jewelry", title="Jewelry"))

    page = create_page(admin_client, {**page_payload("/earrings", title="Earrings"), "nav_parent_id": jewelry["id"]})

    assert page["nav_parent_id"] == jewelry["id"]


def test_create_page_under_an_unknown_page_returns_422(admin_client: TestClient) -> None:
    res = admin_client.post(URL, json={**page_payload("/earrings"), "nav_parent_id": 9999})

    assert_api_error(res, resource=RESOURCE, action="create", code="ADMIN_PAGE_NAV_PARENT_UNKNOWN", status_code=422)


def test_create_page_two_levels_deep_returns_422(admin_client: TestClient) -> None:
    jewelry = create_page(admin_client, page_payload("/jewelry"))
    earrings = create_page(admin_client, {**page_payload("/earrings"), "nav_parent_id": jewelry["id"]})

    res = admin_client.post(URL, json={**page_payload("/studs"), "nav_parent_id": earrings["id"]})

    assert_api_error(res, resource=RESOURCE, action="create", code="ADMIN_PAGE_NAV_TOO_DEEP", status_code=422)
