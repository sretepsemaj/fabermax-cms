from __future__ import annotations

from fastapi.testclient import TestClient

from tests.support.api import assert_api_success
from tests.support.helpers.media import (
    RESOURCE,
    URL,
    assert_media_error,
    media_file,
    save_media,
)
from tests.support.helpers.sites import TwoSiteOwners
from tests.support.payloads.media import upload_media_item


def _file_keys(client: TestClient) -> set[str]:
    items = assert_api_success(client.get(URL), resource=RESOURCE, action="list")["data"]["items"]
    return {item["file_key"] for item in items}


def test_media_list_shows_only_the_sites_own_media(sites: TwoSiteOwners) -> None:
    landing = upload_media_item(sites.landing.client)
    customer = upload_media_item(sites.customer.client)

    assert _file_keys(sites.landing.client) == {landing["file_key"]}
    assert _file_keys(sites.customer.client) == {customer["file_key"]}


def test_media_labels_count_only_the_sites_own_media(sites: TwoSiteOwners) -> None:
    upload_media_item(sites.landing.client, collection="prints")

    res = sites.customer.client.get(f"{URL}/labels")

    labels = assert_api_success(res, resource=RESOURCE, action="get")["data"]
    assert labels == {"roles": [], "collections": [], "categories": []}


def test_another_sites_media_is_not_found_on_read(sites: TwoSiteOwners) -> None:
    item = upload_media_item(sites.landing.client)

    res = sites.customer.client.get(f"{URL}/{item['file_key']}")

    assert_media_error(res, action="get", code="ADMIN_MEDIA_NOT_FOUND", status_code=404)


def test_another_sites_media_cannot_be_saved(sites: TwoSiteOwners) -> None:
    item = upload_media_item(sites.landing.client, title="Original")

    res = save_media(sites.customer.client, item["file_key"], title="Taken over")

    assert res.status_code == 404, res.text
    still = sites.landing.client.get(f"{URL}/{item['file_key']}")
    assert assert_api_success(still, resource=RESOURCE, action="get")["data"]["media"]["title"] == "Original"


def test_another_sites_media_cannot_be_deleted(sites: TwoSiteOwners) -> None:
    item = upload_media_item(sites.landing.client)

    res = sites.customer.client.delete(f"{URL}/{item['file_key']}")

    assert_media_error(res, action="delete", code="ADMIN_MEDIA_NOT_FOUND", status_code=404)
    assert _file_keys(sites.landing.client) == {item["file_key"]}
    assert media_file(item["file_path"]).is_file()


def test_uploads_are_stored_in_the_sites_own_folder(sites: TwoSiteOwners) -> None:
    landing = upload_media_item(sites.landing.client)
    customer = upload_media_item(sites.customer.client)

    assert f"/sites/{sites.landing.site.public_id}/" in landing["file_path"]
    assert f"/sites/{sites.customer.site.public_id}/" in customer["file_path"]
