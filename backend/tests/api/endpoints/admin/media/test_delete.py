from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Media
from tests.support.api import assert_api_success
from tests.support.contracts.media import (
    assert_media_delete_contract,
    assert_media_list_data,
)
from tests.support.helpers.media import (
    RESOURCE,
    UNKNOWN_KEY,
    URL,
    assert_media_error,
    media_file,
)
from tests.support.payloads.media import (
    upload_media_item,
)


def test_delete_media_soft_deletes(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client, status="published", is_featured="true")

    res = admin_client.delete(f"{URL}/{created['file_key']}")

    data = assert_api_success(res, resource=RESOURCE, action="delete")["data"]
    assert_media_delete_contract(data)
    assert data["deleted"] is True
    assert data["soft_deleted"] is True
    assert data["file_key"] == created["file_key"]
    assert data["media"]["is_deleted"] is True
    assert data["media"]["deleted_at"] is not None


def test_delete_media_keeps_editorial_status(admin_client: TestClient, db: Session) -> None:
    created = upload_media_item(admin_client, status="published", is_featured="true")

    admin_client.delete(f"{URL}/{created['file_key']}")

    row = db.execute(select(Media).where(Media.file_key == created["file_key"])).scalar_one()
    assert (row.status, row.is_featured) == ("published", True)


def test_delete_media_keeps_database_row(admin_client: TestClient, db: Session) -> None:
    created = upload_media_item(admin_client)

    admin_client.delete(f"{URL}/{created['file_key']}")

    row = db.execute(select(Media).where(Media.file_key == created["file_key"])).scalar_one()
    assert row.is_deleted is True


def test_delete_media_removes_files_from_disk(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client)

    admin_client.delete(f"{URL}/{created['file_key']}")

    assert not media_file(created["file_path"]).exists()
    assert not media_file(created["thumb_path"]).exists()
    assert admin_client.get(created["file_path"]).status_code == 404


def test_delete_media_removes_its_sizes(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client)

    admin_client.delete(f"{URL}/{created['file_key']}")

    sizes = media_file(created["file_path"]).parent.parent / "sizes"
    assert list(sizes.iterdir()) == []


def test_deleted_media_is_hidden_from_get(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client)
    admin_client.delete(f"{URL}/{created['file_key']}")

    res = admin_client.get(f"{URL}/{created['file_key']}")

    assert_media_error(res, action="get", code="ADMIN_MEDIA_NOT_FOUND", status_code=404)


def test_deleted_media_is_hidden_from_list(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client)
    admin_client.delete(f"{URL}/{created['file_key']}")

    res = admin_client.get(URL)

    assert assert_media_list_data(assert_api_success(res, resource=RESOURCE, action="list")) == []


def test_delete_media_twice_returns_404(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client)
    admin_client.delete(f"{URL}/{created['file_key']}")

    res = admin_client.delete(f"{URL}/{created['file_key']}")

    assert_media_error(res, action="delete", code="ADMIN_MEDIA_NOT_FOUND", status_code=404)


def test_delete_unknown_media_returns_404(admin_client: TestClient) -> None:
    res = admin_client.delete(f"{URL}/{UNKNOWN_KEY}")

    assert_media_error(res, action="delete", code="ADMIN_MEDIA_NOT_FOUND", status_code=404)
