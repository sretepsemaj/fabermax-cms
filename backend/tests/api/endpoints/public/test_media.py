from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.support.api import assert_api_error, assert_api_success
from tests.support.contracts.media import (
    assert_media_labels_contract,
    assert_media_list_data,
)
from tests.support.helpers.sites import TwoSiteOwners, on_site
from tests.support.payloads.media import (
    MEDIA_SAVE_EXPECTED,
    MEDIA_SAVE_FORM,
    MEDIA_UPLOAD_FORM,
    upload_media_item,
)

URL = "/api/public/v1/media"
ADMIN_URL = "/api/admin/v1/media"
RESOURCE = "public.media"


def _list(client: TestClient, path: str = "", **params: Any) -> list[dict[str, Any]]:
    res = client.get(f"{URL}{path}", params=params)
    body = assert_api_success(res, resource=RESOURCE, action="list")
    return assert_media_list_data(body, public=True)


def _keys(items: list[dict[str, Any]]) -> list[str]:
    return [item["file_key"] for item in items]


def _published(client: TestClient, **form: str) -> dict[str, Any]:
    return upload_media_item(client, status="published", **form)


# --- list -----------------------------------------------------------------


def test_list_public_media_needs_no_login(client: TestClient) -> None:
    assert _list(client) == []


def test_list_public_media_reflects_admin_update(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client, **MEDIA_UPLOAD_FORM)
    admin_client.post(f"{ADMIN_URL}/{created['file_key']}/save", data=MEDIA_SAVE_FORM)

    items = _list(admin_client, media_role="content_image", collection="agent-tests")

    assert _keys(items) == [created["file_key"]]
    for key, expected in MEDIA_SAVE_EXPECTED.items():
        if key != "status":
            assert items[0][key] == expected, key


def test_list_public_media_excludes_drafts(admin_client: TestClient) -> None:
    published = _published(admin_client)
    upload_media_item(admin_client, status="draft")

    assert _keys(_list(admin_client)) == [published["file_key"]]


def test_list_public_media_excludes_archived(admin_client: TestClient) -> None:
    published = _published(admin_client)
    upload_media_item(admin_client, status="archived")

    assert _keys(_list(admin_client)) == [published["file_key"]]


def test_list_public_media_excludes_deleted(admin_client: TestClient) -> None:
    published = _published(admin_client)
    deleted = _published(admin_client)
    admin_client.delete(f"{ADMIN_URL}/{deleted['file_key']}")

    assert _keys(_list(admin_client)) == [published["file_key"]]


def test_list_public_media_filters_by_media_role(admin_client: TestClient) -> None:
    content = _published(admin_client, media_role="content_image")
    _published(admin_client, media_role="home_image")

    assert _keys(_list(admin_client, media_role="content_image")) == [content["file_key"]]


def test_list_public_media_filters_by_collection(admin_client: TestClient) -> None:
    prints = _published(admin_client, collection="prints")
    _published(admin_client, collection="paintings")

    assert _keys(_list(admin_client, collection="prints")) == [prints["file_key"]]


def test_list_public_media_filters_by_category(admin_client: TestClient) -> None:
    birds = _published(admin_client, category="birds")
    _published(admin_client, category="trees")

    assert _keys(_list(admin_client, category="birds")) == [birds["file_key"]]


def test_list_public_media_filters_by_featured(admin_client: TestClient) -> None:
    featured = _published(admin_client, is_featured="true")
    _published(admin_client)

    assert _keys(_list(admin_client, featured="true")) == [featured["file_key"]]


def test_list_public_media_sorts_by_title(admin_client: TestClient) -> None:
    beta = _published(admin_client, title="Beta")
    alpha = _published(admin_client, title="Alpha")

    items = _list(admin_client, sort="title")

    assert _keys(items) == [alpha["file_key"], beta["file_key"]]


def test_list_public_media_respects_limit_and_offset(admin_client: TestClient) -> None:
    first = _published(admin_client)
    second = _published(admin_client)

    assert _keys(_list(admin_client, limit=1)) == [second["file_key"]]
    assert _keys(_list(admin_client, limit=1, offset=1)) == [first["file_key"]]


def test_list_public_media_hides_status_and_deletion_fields(admin_client: TestClient) -> None:
    _published(admin_client)

    item = _list(admin_client)[0]

    assert {"status", "is_deleted", "deleted_at"}.isdisjoint(item)


def test_list_public_media_sorts_newest_first(admin_client: TestClient) -> None:
    first = _published(admin_client)
    second = _published(admin_client)

    assert _keys(_list(admin_client, sort="newest")) == [second["file_key"], first["file_key"]]


def test_list_public_media_sorts_by_sort_order_by_default(admin_client: TestClient) -> None:
    later = _published(admin_client, sort_order="2")
    earlier = _published(admin_client, sort_order="1")

    assert _keys(_list(admin_client)) == [earlier["file_key"], later["file_key"]]


def test_list_public_media_rejects_unknown_sort(client: TestClient) -> None:
    res = client.get(URL, params={"sort": "random"})

    assert_api_error(
        res, resource=RESOURCE, action="list", code="VALIDATION_ERROR", status_code=422
    )


def test_list_public_media_rejects_limit_over_100(client: TestClient) -> None:
    res = client.get(URL, params={"limit": 101})

    assert res.status_code == 422, res.text


# --- featured -------------------------------------------------------------


def test_featured_public_media_needs_no_login(client: TestClient) -> None:
    assert _list(client, "/featured") == []


def test_featured_public_media_includes_published_featured(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client, **MEDIA_UPLOAD_FORM)
    admin_client.post(f"{ADMIN_URL}/{created['file_key']}/save", data=MEDIA_SAVE_FORM)

    items = _list(admin_client, "/featured", limit=12)

    assert _keys(items) == [created["file_key"]]
    assert items[0]["is_featured"] is True


def test_featured_public_media_excludes_unfeatured(admin_client: TestClient) -> None:
    featured = _published(admin_client, is_featured="true")
    _published(admin_client)

    assert _keys(_list(admin_client, "/featured")) == [featured["file_key"]]


def test_featured_public_media_excludes_unpublished(admin_client: TestClient) -> None:
    featured = _published(admin_client, is_featured="true")
    admin_client.post(f"{ADMIN_URL}/{featured['file_key']}/save", data={"status": "draft"})

    assert _list(admin_client, "/featured") == []


def test_featured_public_media_excludes_deleted(admin_client: TestClient) -> None:
    featured = _published(admin_client, is_featured="true")
    admin_client.delete(f"{ADMIN_URL}/{featured['file_key']}")

    assert _list(admin_client, "/featured") == []


def test_featured_public_media_respects_limit(admin_client: TestClient) -> None:
    _published(admin_client, is_featured="true")
    newest = _published(admin_client, is_featured="true")

    assert _keys(_list(admin_client, "/featured", limit=1)) == [newest["file_key"]]


def test_featured_public_media_rejects_limit_over_50(client: TestClient) -> None:
    res = client.get(f"{URL}/featured", params={"limit": 51})

    assert res.status_code == 422, res.text


# --- labels ---------------------------------------------------------------


def test_public_media_labels_need_no_login(client: TestClient) -> None:
    res = client.get(f"{URL}/labels")

    labels = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert_media_labels_contract(labels)
    assert labels == {
        "roles": [
            {"value": "media_image", "label": "Media Image", "count": 0, "collection": None}
        ],
        "collections": [],
        "categories": [],
    }


def test_public_media_labels_count_only_published(admin_client: TestClient) -> None:
    _published(admin_client, collection="prints", category="birds")
    upload_media_item(admin_client, collection="drafts", category="sketches")

    res = admin_client.get(f"{URL}/labels")

    labels = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert labels["roles"][0]["count"] == 1
    assert labels["collections"] == [
        {"value": "prints", "label": "Prints", "count": 1, "collection": None}
    ]
    assert labels["categories"] == [
        {"value": "birds", "label": "Birds", "count": 1, "collection": "prints"}
    ]


def test_public_media_labels_filter_by_media_role(admin_client: TestClient) -> None:
    _published(admin_client, media_role="content_image", collection="prints")
    _published(admin_client, collection="library")

    res = admin_client.get(f"{URL}/labels", params={"media_role": "content_image"})

    labels = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert labels["roles"] == [
        {"value": "content_image", "label": "Content Image", "count": 1, "collection": None}
    ]
    assert [item["value"] for item in labels["collections"]] == ["prints"]


def test_deleted_featured_media_does_not_count_toward_featured_limit(
    admin_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("app.services.media._policies.MAX_FEATURED_MEDIA", 1)
    deleted = _published(admin_client, is_featured="true")
    admin_client.delete(f"{ADMIN_URL}/{deleted['file_key']}")

    featured = _published(admin_client, is_featured="true")

    assert _keys(_list(admin_client, "/featured")) == [featured["file_key"]]


def test_public_media_is_each_sites_own(client: TestClient, sites: TwoSiteOwners) -> None:
    landing = upload_media_item(sites.landing.client, status="published", is_featured="true", collection="prints")
    customer = upload_media_item(sites.customer.client, status="published", is_featured="true", collection="prints")

    def keys(res) -> list[str]:
        return [item["file_key"] for item in res.json()["data"]["items"]]

    on_landing = on_site(sites.landing.site)
    assert keys(client.get(URL, headers=on_landing)) == [landing["file_key"]]
    assert keys(client.get(f"{URL}/featured", headers=on_landing)) == [landing["file_key"]]
    assert keys(sites.customer.client.get(URL)) == [customer["file_key"]]
    assert keys(sites.customer.client.get(f"{URL}/featured")) == [customer["file_key"]]
    labels = client.get(f"{URL}/labels", headers=on_landing).json()["data"]
    assert [c["count"] for c in labels["collections"]] == [1]
