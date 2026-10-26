from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.media import (
    assert_media_data,
    assert_media_labels_contract,
    assert_media_list_data,
    assert_utc_timestamp,
)
from tests.support.helpers.media import (
    RESOURCE,
    UNKNOWN_KEY,
    URL,
    assert_media_error,
)
from tests.support.payloads.media import (
    MEDIA_UPLOAD_FORM,
    upload_media_item,
)


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("get", ""),
        ("get", "/labels"),
        ("get", f"/{UNKNOWN_KEY}"),
        ("post", "/upload"),
        ("post", f"/{UNKNOWN_KEY}/save"),
        ("delete", f"/{UNKNOWN_KEY}"),
    ],
)
def test_admin_media_route_requires_admin(client: TestClient, method: str, path: str) -> None:
    res = client.request(method, f"{URL}{path}")

    assert_api_error(
        res,
        resource="admin.auth",
        action="get",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )


def test_get_media_returns_uploaded_item(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client, **MEDIA_UPLOAD_FORM)

    res = admin_client.get(f"{URL}/{created['file_key']}")

    body = assert_api_success(res, resource=RESOURCE, action="get")
    assert assert_media_data(body["data"]) == created


def test_get_media_accepts_webp_suffix_on_file_key(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client)

    res = admin_client.get(f"{URL}/{created['file_key']}.webp")

    body = assert_api_success(res, resource=RESOURCE, action="get")
    assert body["data"]["media"]["file_key"] == created["file_key"]


def test_get_unknown_media_returns_404(admin_client: TestClient) -> None:
    res = admin_client.get(f"{URL}/{UNKNOWN_KEY}")

    assert_media_error(res, action="get", code="ADMIN_MEDIA_NOT_FOUND", status_code=404)


def test_get_media_rejects_backslash_in_file_key(admin_client: TestClient) -> None:
    res = admin_client.get(f"{URL}/..%5Csecret")

    assert_media_error(
        res, action="get", code="ADMIN_MEDIA_INVALID_REQUEST", status_code=400
    )


def test_media_error_codes_are_upper_snake_case(admin_client: TestClient) -> None:
    res = admin_client.get(f"{URL}/{UNKNOWN_KEY}")

    assert_api_error(
        res,
        resource=RESOURCE,
        action="get",
        code="ADMIN_MEDIA_NOT_FOUND",
        status_code=404,
    )


def test_list_media_is_empty_on_fresh_install(admin_client: TestClient) -> None:
    res = admin_client.get(URL)

    body = assert_api_success(res, resource=RESOURCE, action="list")
    assert assert_media_list_data(body) == []


def test_list_media_includes_uploaded_item(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client, **MEDIA_UPLOAD_FORM)

    res = admin_client.get(URL)

    items = assert_media_list_data(assert_api_success(res, resource=RESOURCE, action="list"))
    assert [item["file_key"] for item in items] == [created["file_key"]]


def test_list_media_includes_drafts_and_published(admin_client: TestClient) -> None:
    upload_media_item(admin_client, status="draft")
    upload_media_item(admin_client, status="published")

    res = admin_client.get(URL)

    items = assert_media_list_data(assert_api_success(res, resource=RESOURCE, action="list"))
    assert sorted(item["status"] for item in items) == ["draft", "published"]


def test_list_media_returns_newest_first(admin_client: TestClient) -> None:
    first = upload_media_item(admin_client, title="First")
    second = upload_media_item(admin_client, title="Second")

    res = admin_client.get(URL)

    items = assert_media_list_data(assert_api_success(res, resource=RESOURCE, action="list"))
    assert [item["file_key"] for item in items] == [second["file_key"], first["file_key"]]


def test_list_media_filters_by_media_role(admin_client: TestClient) -> None:
    content = upload_media_item(admin_client, media_role="content_image")
    upload_media_item(admin_client, media_role="home_image")

    res = admin_client.get(URL, params={"media_role": "content_image"})

    items = assert_media_list_data(assert_api_success(res, resource=RESOURCE, action="list"))
    assert [item["file_key"] for item in items] == [content["file_key"]]


def test_media_labels_are_empty_on_fresh_install(admin_client: TestClient) -> None:
    res = admin_client.get(f"{URL}/labels")

    body = assert_api_success(res, resource=RESOURCE, action="get")
    assert_media_labels_contract(body["data"])
    assert body["data"] == {"roles": [], "collections": [], "categories": []}


def test_media_labels_count_uploads(admin_client: TestClient) -> None:
    upload_media_item(admin_client, collection="prints", category="birds")
    upload_media_item(admin_client, collection="prints", category="birds", status="published")

    res = admin_client.get(f"{URL}/labels")

    labels = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert_media_labels_contract(labels)
    assert labels["roles"] == [
        {"value": "media_image", "label": "Media Image", "count": 2, "collection": None}
    ]
    assert labels["collections"] == [
        {"value": "prints", "label": "Prints", "count": 2, "collection": None}
    ]
    assert labels["categories"] == [
        {"value": "birds", "label": "Birds", "count": 2, "collection": "prints"}
    ]


def test_media_labels_exclude_deleted_media(admin_client: TestClient) -> None:
    media = upload_media_item(admin_client, collection="prints")
    admin_client.delete(f"{URL}/{media['file_key']}")

    res = admin_client.get(f"{URL}/labels")

    labels = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert labels == {"roles": [], "collections": [], "categories": []}


def test_get_media_returns_int_id_and_utc_timestamps(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client)

    res = admin_client.get(f"{URL}/{created['file_key']}")

    media = assert_api_success(res, resource=RESOURCE, action="get")["data"]["media"]
    assert isinstance(media["id"], int)
    assert_utc_timestamp(media["created_at"], "created_at")
    assert_utc_timestamp(media["updated_at"], "updated_at")
    assert media["deleted_at"] is None
