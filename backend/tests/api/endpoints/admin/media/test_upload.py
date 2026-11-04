from __future__ import annotations

import re

import pytest
from fastapi.testclient import TestClient

from app.core import config
from tests.support.api import assert_api_success
from tests.support.contracts.media import (
    assert_media_data,
    assert_media_list_data,
)
from tests.support.helpers.media import (
    RESOURCE,
    URL,
    assert_media_error,
    media_file,
)
from tests.support.payloads.media import (
    FIXTURE_PDF,
    FIXTURE_PNG,
    MEDIA_UPLOAD_FORM,
    small_image_bytes,
    upload_media,
    upload_media_item,
)


def test_upload_png_fixture_creates_media_item(admin_client: TestClient) -> None:
    with FIXTURE_PNG.open("rb") as image:
        res = admin_client.post(
            f"{URL}/upload",
            files={"file": ("test_image.png", image, "image/png")},
            data=MEDIA_UPLOAD_FORM,
        )

    body = assert_api_success(res, resource=RESOURCE, action="create")
    media = assert_media_data(body["data"])
    assert media["title"] == "Agent Test Media Upload"
    assert media["description"] == "Agent test media upload body"
    assert media["collection"] == "agent-tests"
    assert media["category"] == "contract"
    assert media["tags"] == ["agent", "contract"]
    assert media["materials"] == ["png", "test"]
    assert media["status"] == "draft"
    assert media["is_featured"] is False
    assert media["media_role"] == "content_image"
    assert media["is_deleted"] is False


def test_upload_writes_webp_and_thumb_files(admin_client: TestClient) -> None:
    media = upload_media_item(admin_client)

    assert media["file_path"].endswith(f"/webp/{media['file_key']}.webp")
    assert media["thumb_path"].endswith(f"/thumbs/{media['file_key']}-thumb.webp")
    assert media_file(media["file_path"]).is_file()
    assert media_file(media["thumb_path"]).is_file()


def test_upload_writes_each_size(admin_client: TestClient) -> None:
    media = upload_media_item(admin_client)
    sizes = media_file(media["file_path"]).parent.parent / "sizes"

    assert sorted(path.name for path in sizes.iterdir()) == [
        f"{media['file_key']}-1280.webp",
        f"{media['file_key']}-640.webp",
    ]


def test_upload_files_are_served_under_media_url(admin_client: TestClient) -> None:
    media = upload_media_item(admin_client)

    assert admin_client.get(media["file_path"]).status_code == 200
    assert admin_client.get(media["thumb_path"]).status_code == 200


def test_upload_records_webp_mime_and_dimensions(admin_client: TestClient) -> None:
    media = upload_media_item(admin_client, small_image_bytes(40, 30))

    assert media["mime_type"] == "image/webp"
    assert (media["width"], media["height"]) == (40, 30)
    assert isinstance(media["file_size"], int) and media["file_size"] > 0


def test_upload_accepts_jpeg(admin_client: TestClient) -> None:
    res = upload_media(
        admin_client,
        content=small_image_bytes(image_format="JPEG"),
        filename="small.jpg",
        content_type="image/jpeg",
    )

    assert_api_success(res, resource=RESOURCE, action="create")


def test_upload_defaults_to_draft_library_image(admin_client: TestClient) -> None:
    media = upload_media_item(admin_client)

    assert media["status"] == "draft"
    assert media["media_role"] == "media_image"
    assert media["is_featured"] is False
    assert media["detail_display_preset"] == "square"
    # Each site stores media in its own folder, named by the site's public id.
    assert re.match(r"^/media/sites/[0-9a-f-]{36}/images/library/webp/", media["file_path"])


def test_upload_slugifies_collection_and_category(admin_client: TestClient) -> None:
    media = upload_media_item(admin_client, collection="Summer Show", category="Oil Paint")

    assert media["collection"] == "summer-show"
    assert media["category"] == "oil-paint"


def test_upload_gives_same_title_unique_slugs(admin_client: TestClient) -> None:
    first = upload_media_item(admin_client, title="Blue Bowl")
    second = upload_media_item(admin_client, title="Blue Bowl")

    assert first["slug"] == "blue-bowl"
    assert second["slug"] == "blue-bowl-2"


def test_upload_published_featured_is_featured(admin_client: TestClient) -> None:
    media = upload_media_item(admin_client, status="published", is_featured="true")

    assert media["status"] == "published"
    assert media["is_featured"] is True


def test_upload_unpublished_media_is_never_featured(admin_client: TestClient) -> None:
    media = upload_media_item(admin_client, status="draft", is_featured="true")

    assert media["is_featured"] is False


def test_upload_rejects_pdf(admin_client: TestClient) -> None:
    res = upload_media(
        admin_client,
        content=FIXTURE_PDF.read_bytes(),
        filename="test_image.pdf",
        content_type="application/pdf",
    )

    assert_media_error(
        res, action="create", code="ADMIN_MEDIA_INVALID_REQUEST", status_code=400
    )


def test_upload_rejects_undecodable_image(admin_client: TestClient) -> None:
    res = upload_media(admin_client, content=b"not an image")

    assert_media_error(
        res, action="create", code="ADMIN_MEDIA_INVALID_REQUEST", status_code=400
    )


def test_upload_rejects_invalid_status(admin_client: TestClient) -> None:
    res = upload_media(admin_client, status="live")

    assert_media_error(res, action="create", code="VALIDATION_ERROR", status_code=422)


def test_upload_rejected_upload_creates_no_row(admin_client: TestClient) -> None:
    upload_media(admin_client, status="live")

    res = admin_client.get(URL)

    assert assert_media_list_data(assert_api_success(res, resource=RESOURCE, action="list")) == []


def test_upload_rejected_upload_leaves_no_files(admin_client: TestClient) -> None:
    upload_media(admin_client, status="live")

    assert [p for p in config.MEDIA_DIR.rglob("*") if p.is_file()] == []


def test_upload_rejects_featured_over_limit(
    admin_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("app.services.media._policies.MAX_FEATURED_MEDIA", 1)
    upload_media_item(admin_client, status="published", is_featured="true")

    res = upload_media(admin_client, status="published", is_featured="true")

    assert_media_error(
        res, action="create", code="ADMIN_MEDIA_INVALID_REQUEST", status_code=400
    )


def test_upload_over_size_limit_returns_413(
    admin_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("app.services.media.images.uploads.MAX_UPLOAD_SIZE_MB", 0)

    res = upload_media(admin_client)

    assert_media_error(
        res, action="create", code="ADMIN_MEDIA_UPLOAD_TOO_LARGE", status_code=413
    )


def test_upload_without_file_returns_422(admin_client: TestClient) -> None:
    res = admin_client.post(f"{URL}/upload", data={"title": "No file"})

    assert res.status_code == 422, res.text


def test_upload_leaves_no_temporary_files(admin_client: TestClient) -> None:
    upload_media_item(admin_client)

    assert list(config.MEDIA_DIR.rglob("*.tmp")) == []


def test_upload_without_collection_or_category_stores_none(admin_client: TestClient) -> None:
    media = upload_media_item(admin_client)

    assert media["collection"] is None
    assert media["category"] is None


def test_upload_stores_alt_text(admin_client: TestClient) -> None:
    media = upload_media_item(admin_client, alt_text="A blue bowl")

    assert media["alt_text"] == "A blue bowl"


def test_upload_stores_sort_order(admin_client: TestClient) -> None:
    media = upload_media_item(admin_client, sort_order="3")

    assert media["sort_order"] == 3


def test_upload_stores_detail_display_preset(admin_client: TestClient) -> None:
    media = upload_media_item(admin_client, detail_display_preset="vertical")

    assert media["detail_display_preset"] == "vertical"


@pytest.mark.parametrize(
    "form",
    [
        {"media_role": "gallery_image"},
        {"detail_display_preset": "wide"},
        {"media_type": "video"},
        {"collection": "!!!"},
        {"sort_order": "first"},
        {"slug": "chosen-slug"},
    ],
    ids=["role", "display_preset", "media_type", "collection", "sort_order", "unknown_field"],
)
def test_upload_rejects_invalid_form_field(admin_client: TestClient, form: dict[str, str]) -> None:
    res = admin_client.post(
        f"{URL}/upload", files={"file": ("small.png", small_image_bytes(), "image/png")}, data=form
    )

    assert_media_error(res, action="create", code="VALIDATION_ERROR", status_code=422)
