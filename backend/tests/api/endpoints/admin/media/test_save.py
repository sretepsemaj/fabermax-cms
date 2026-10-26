from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import config
from app.models import Media
from tests.support.api import assert_api_success
from tests.support.contracts.media import (
    assert_media_data,
)
from tests.support.helpers.media import (
    RESOURCE,
    UNKNOWN_KEY,
    URL,
    assert_media_error,
    media_file,
    save_media,
)
from tests.support.payloads.media import (
    FIXTURE_PDF,
    MEDIA_SAVE_EXPECTED,
    MEDIA_SAVE_FORM,
    MEDIA_UPLOAD_FORM,
    small_image_bytes,
    upload_media_item,
)


def test_save_media_returns_updated_values(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client, **MEDIA_UPLOAD_FORM)

    res = save_media(admin_client, created["file_key"], **MEDIA_SAVE_FORM)

    media = assert_media_data(assert_api_success(res, resource=RESOURCE, action="update")["data"])
    assert media["file_key"] == created["file_key"]
    for key, expected in MEDIA_SAVE_EXPECTED.items():
        assert media[key] == expected, key


def test_save_media_persists(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client, **MEDIA_UPLOAD_FORM)
    save_media(admin_client, created["file_key"], **MEDIA_SAVE_FORM)

    res = admin_client.get(f"{URL}/{created['file_key']}")

    media = assert_api_success(res, resource=RESOURCE, action="get")["data"]["media"]
    for key, expected in MEDIA_SAVE_EXPECTED.items():
        assert media[key] == expected, key


def test_save_media_keeps_fields_not_sent(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client, **MEDIA_UPLOAD_FORM)

    res = save_media(admin_client, created["file_key"], title="Only Title")

    media = assert_api_success(res, resource=RESOURCE, action="update")["data"]["media"]
    assert media["title"] == "Only Title"
    for key in ("description", "collection", "category", "tags", "materials", "media_role"):
        assert media[key] == created[key], key


@pytest.mark.xfail(
    strict=True,
    reason="FastAPI turns an empty form field into None, so the endpoint drops it "
    "and patch_string's 'empty string clears the field' path is unreachable",
)
def test_save_media_empty_price_clears_it(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client, price="42")

    res = save_media(admin_client, created["file_key"], price="")

    media = assert_api_success(res, resource=RESOURCE, action="update")["data"]["media"]
    assert media["price"] is None


def test_save_media_unfeatures_when_unpublished(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client, status="published", is_featured="true")

    res = save_media(admin_client, created["file_key"], status="draft")

    media = assert_api_success(res, resource=RESOURCE, action="update")["data"]["media"]
    assert media["status"] == "draft"
    assert media["is_featured"] is False


def test_save_media_replaces_image_file(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client)

    res = admin_client.post(
        f"{URL}/{created['file_key']}/save",
        files={"file": ("new.png", small_image_bytes(50, 10), "image/png")},
    )

    media = assert_api_success(res, resource=RESOURCE, action="update")["data"]["media"]
    assert (media["width"], media["height"]) == (50, 10)
    assert media_file(media["file_path"]).is_file()


def test_save_media_rejects_wrong_file_type(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client)

    res = admin_client.post(
        f"{URL}/{created['file_key']}/save",
        files={"file": ("test_image.pdf", FIXTURE_PDF.read_bytes(), "application/pdf")},
    )

    assert_media_error(
        res, action="update", code="ADMIN_MEDIA_INVALID_REQUEST", status_code=400
    )


def test_save_media_rejects_invalid_status(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client)

    res = save_media(admin_client, created["file_key"], status="live")

    assert_media_error(
        res, action="update", code="ADMIN_MEDIA_INVALID_REQUEST", status_code=400
    )


def test_save_media_rejects_featured_over_limit(
    admin_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("app.services.media._policies.MAX_FEATURED_MEDIA", 1)
    upload_media_item(admin_client, status="published", is_featured="true")
    other = upload_media_item(admin_client, status="published")

    res = save_media(admin_client, other["file_key"], is_featured="true")

    assert_media_error(
        res, action="update", code="ADMIN_MEDIA_INVALID_REQUEST", status_code=400
    )


def test_save_unknown_media_returns_404(admin_client: TestClient) -> None:
    res = save_media(admin_client, UNKNOWN_KEY, title="Ghost")

    assert_media_error(res, action="update", code="ADMIN_MEDIA_NOT_FOUND", status_code=404)


def test_save_deleted_media_returns_404(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client)
    admin_client.delete(f"{URL}/{created['file_key']}")

    res = save_media(admin_client, created["file_key"], status="published")

    assert_media_error(res, action="update", code="ADMIN_MEDIA_NOT_FOUND", status_code=404)


def test_save_deleted_media_does_not_republish_it(admin_client: TestClient, db: Session) -> None:
    created = upload_media_item(admin_client)
    admin_client.delete(f"{URL}/{created['file_key']}")

    save_media(admin_client, created["file_key"], status="published")

    row = db.execute(select(Media).where(Media.file_key == created["file_key"])).scalar_one()
    assert row.is_deleted is True
    assert row.status == "archived"


def test_rejected_save_keeps_original_image_file(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client)
    original = media_file(created["file_path"]).read_bytes()
    original_thumb = media_file(created["thumb_path"]).read_bytes()

    res = admin_client.post(
        f"{URL}/{created['file_key']}/save",
        data={"status": "live"},
        files={"file": ("new.png", small_image_bytes(50, 10), "image/png")},
    )

    assert res.status_code == 400, res.text
    assert media_file(created["file_path"]).read_bytes() == original
    assert media_file(created["thumb_path"]).read_bytes() == original_thumb


def test_rejected_save_with_new_role_keeps_original_files(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client)

    res = admin_client.post(
        f"{URL}/{created['file_key']}/save",
        data={"status": "live", "media_role": "home_image"},
        files={"file": ("new.png", small_image_bytes(50, 10), "image/png")},
    )

    assert res.status_code == 400, res.text
    assert media_file(created["file_path"]).is_file()
    assert media_file(created["thumb_path"]).is_file()
    stray = [p for p in media_file(created["file_path"]).parents[2].rglob("*.webp") if "home" in p.parts]
    assert stray == []


def test_save_with_new_role_moves_files_and_removes_old_ones(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client)

    res = admin_client.post(
        f"{URL}/{created['file_key']}/save",
        data={"media_role": "home_image"},
        files={"file": ("new.png", small_image_bytes(50, 10), "image/png")},
    )

    media = assert_api_success(res, resource=RESOURCE, action="update")["data"]["media"]
    assert media_file(media["file_path"]).is_file()
    assert media_file(media["thumb_path"]).is_file()
    assert not media_file(created["file_path"]).exists()
    assert not media_file(created["thumb_path"]).exists()


def test_save_with_new_image_leaves_no_temporary_files(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client)

    admin_client.post(
        f"{URL}/{created['file_key']}/save",
        files={"file": ("new.png", small_image_bytes(50, 10), "image/png")},
    )

    assert list(config.MEDIA_DIR.rglob("*.tmp")) == []


def test_save_media_twice_keeps_slug(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client, title="Blue Bowl")

    first = save_media(admin_client, created["file_key"], title="Blue Bowl")
    second = save_media(admin_client, created["file_key"], title="Blue Bowl")

    slugs = [
        created["slug"],
        assert_api_success(first, resource=RESOURCE, action="update")["data"]["media"]["slug"],
        assert_api_success(second, resource=RESOURCE, action="update")["data"]["media"]["slug"],
    ]
    assert slugs == ["blue-bowl", "blue-bowl", "blue-bowl"]


def test_save_media_without_title_change_keeps_slug(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client, title="Blue Bowl")

    res = save_media(admin_client, created["file_key"], description="Glazed stoneware")

    media = assert_api_success(res, resource=RESOURCE, action="update")["data"]["media"]
    assert media["slug"] == "blue-bowl"


def test_save_media_with_new_title_updates_slug(admin_client: TestClient) -> None:
    created = upload_media_item(admin_client, title="Blue Bowl")

    res = save_media(admin_client, created["file_key"], title="Green Vase")

    media = assert_api_success(res, resource=RESOURCE, action="update")["data"]["media"]
    assert media["slug"] == "green-vase"


def test_save_media_title_taken_by_another_item_gets_unique_slug(admin_client: TestClient) -> None:
    upload_media_item(admin_client, title="Blue Bowl")
    other = upload_media_item(admin_client, title="Green Vase")

    res = save_media(admin_client, other["file_key"], title="Blue Bowl")

    media = assert_api_success(res, resource=RESOURCE, action="update")["data"]["media"]
    assert media["slug"] == "blue-bowl-2"
