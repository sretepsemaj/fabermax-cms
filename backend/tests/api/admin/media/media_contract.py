from __future__ import annotations

from typing import Any


EXPECTED_MEDIA_KEYS = {
    "id",
    "file_key",
    "media_type",
    "media_role",
    "status",
    "is_featured",
    "file_path",
    "thumb_path",
    "title",
    "description",
    "price",
    "collection",
    "category",
    "slug",
    "sort_order",
    "tags",
    "materials",
    "is_deleted",
    "deleted_at",
    "updated_at",
}


def assert_media_contract(media: dict[str, Any]) -> None:
    missing = EXPECTED_MEDIA_KEYS - set(media.keys())
    assert not missing, f"Missing media keys: {missing}"

    assert media["id"] is None or isinstance(media["id"], str)
    assert isinstance(media["file_key"], str)
    assert media["file_key"], "file_key must not be empty"
    assert isinstance(media["media_type"], str)
    assert isinstance(media["media_role"], str)
    assert isinstance(media["status"], str)
    assert isinstance(media["is_featured"], bool)
    assert isinstance(media["file_path"], str)
    assert media["file_path"].startswith("/media/")
    assert media["thumb_path"] is None or isinstance(media["thumb_path"], str)
    if media["thumb_path"] is not None:
        assert media["thumb_path"].startswith("/media/")
    assert media["title"] is None or isinstance(media["title"], str)
    assert media["description"] is None or isinstance(media["description"], str)
    assert media["price"] is None or isinstance(media["price"], str)
    assert media["collection"] is None or isinstance(media["collection"], str)
    assert media["category"] is None or isinstance(media["category"], str)
    assert media["slug"] is None or isinstance(media["slug"], str)
    assert media["sort_order"] is None or isinstance(media["sort_order"], int)
    assert isinstance(media["tags"], list)
    assert isinstance(media["materials"], list)
    assert isinstance(media["is_deleted"], bool)


def assert_media_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "media response data must be an object"
    assert "media" in data, "media response data must contain media"

    media = data["media"]
    assert isinstance(media, dict), "data.media must be an object"
    assert_media_contract(media)
    return media
