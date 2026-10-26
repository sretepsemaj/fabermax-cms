from __future__ import annotations

import json

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.services.export.snapshot import list_export_media_db
from tests.support.contracts.media import assert_media_public_contract
from tests.support.payloads.media import upload_media_item


def test_export_media_uses_the_public_media_shape(admin_client: TestClient, db: Session) -> None:
    created = upload_media_item(admin_client, status="published", alt_text="A bowl")

    items = list_export_media_db(db)

    assert [item["file_key"] for item in items] == [created["file_key"]]
    assert_media_public_contract(items[0])
    assert json.loads(json.dumps(items)) == items


def test_export_media_excludes_drafts_and_deleted(admin_client: TestClient, db: Session) -> None:
    upload_media_item(admin_client, status="draft")
    deleted = upload_media_item(admin_client, status="published")
    admin_client.delete(f"/api/admin/v1/media/{deleted['file_key']}")

    assert list_export_media_db(db) == []
