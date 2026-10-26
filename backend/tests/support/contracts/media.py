from __future__ import annotations

from typing import Any

MEDIA_KEYS = {
    "id",
    "file_key",
    "media_type",
    "media_role",
    "status",
    "is_featured",
    "file_path",
    "thumb_path",
    "mime_type",
    "file_size",
    "width",
    "height",
    "title",
    "description",
    "alt_text",
    "price",
    "detail_display_preset",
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
MEDIA_STR_KEYS = {"id", "file_key", "media_type", "media_role", "status", "file_path", "alt_text"}
MEDIA_OPTIONAL_STR_KEYS = {
    "thumb_path",
    "mime_type",
    "title",
    "description",
    "price",
    "collection",
    "category",
    "slug",
    "deleted_at",
    "updated_at",
}
MEDIA_OPTIONAL_INT_KEYS = {"file_size", "width", "height", "sort_order"}
MEDIA_STATUSES = {"draft", "published", "archived"}
DETAIL_DISPLAY_PRESETS = {"vertical", "horizontal", "square"}

LABELS_KEYS = {"roles", "collections", "categories"}
LABEL_ITEM_KEYS = {"value", "label", "count", "collection"}
DELETE_KEYS = {"deleted", "soft_deleted", "file_key", "media"}


def assert_media_contract(media: Any) -> None:
    """A media item as returned by the admin and public media endpoints."""
    assert isinstance(media, dict), "media must be an object"
    assert set(media.keys()) == MEDIA_KEYS, (
        f"media keys mismatch: missing {MEDIA_KEYS - set(media)}, "
        f"extra {set(media) - MEDIA_KEYS}"
    )

    for key in MEDIA_STR_KEYS:
        assert isinstance(media[key], str), f"{key} must be a string"
    for key in MEDIA_OPTIONAL_STR_KEYS:
        assert media[key] is None or isinstance(media[key], str), (
            f"{key} must be a string or null"
        )
    for key in MEDIA_OPTIONAL_INT_KEYS:
        value = media[key]
        assert value is None or (isinstance(value, int) and not isinstance(value, bool)), (
            f"{key} must be an int or null"
        )
    assert isinstance(media["is_featured"], bool)
    assert isinstance(media["is_deleted"], bool)

    assert media["file_key"], "file_key must not be empty"
    assert media["status"] in MEDIA_STATUSES
    assert media["detail_display_preset"] in DETAIL_DISPLAY_PRESETS
    assert media["file_path"].startswith("/media/")
    if media["thumb_path"] is not None:
        assert media["thumb_path"].startswith("/media/")

    for key in ("tags", "materials"):
        assert isinstance(media[key], list), f"{key} must be a list"
        for item in media[key]:
            assert isinstance(item, str), f"{key} items must be strings"


def assert_media_data(data: Any) -> dict[str, Any]:
    """`data` of admin get/create/update: `{"media": <item>}`."""
    assert isinstance(data, dict), "media response data must be an object"
    assert set(data.keys()) == {"media"}, f"data keys mismatch: {set(data.keys())}"
    assert_media_contract(data["media"])
    return data["media"]


def assert_media_list_data(body: dict[str, Any]) -> list[dict[str, Any]]:
    """`data` of a list route: `{"items": [...]}` with meta.count matching."""
    data = body["data"]
    assert isinstance(data, dict), "list data must be an object"
    assert set(data.keys()) == {"items"}, f"list data keys mismatch: {set(data.keys())}"
    items = data["items"]
    assert isinstance(items, list), "data.items must be a list"
    assert body["meta"]["count"] == len(items)
    for item in items:
        assert_media_contract(item)
    return items


def assert_media_delete_contract(data: Any) -> None:
    assert isinstance(data, dict), "delete data must be an object"
    assert set(data.keys()) == DELETE_KEYS, f"delete keys mismatch: {set(data.keys())}"
    assert isinstance(data["deleted"], bool)
    assert isinstance(data["soft_deleted"], bool)
    assert isinstance(data["file_key"], str)
    assert_media_contract(data["media"])


def assert_media_labels_contract(labels: Any) -> None:
    assert isinstance(labels, dict), "labels must be an object"
    assert set(labels.keys()) == LABELS_KEYS, f"labels keys mismatch: {set(labels.keys())}"
    for group in LABELS_KEYS:
        assert isinstance(labels[group], list), f"{group} must be a list"
        for item in labels[group]:
            assert isinstance(item, dict), f"{group} item must be an object"
            assert set(item.keys()) == LABEL_ITEM_KEYS, (
                f"{group} item keys mismatch: {set(item.keys())}"
            )
            assert isinstance(item["value"], str)
            assert isinstance(item["label"], str)
            assert isinstance(item["count"], int)
            assert item["collection"] is None or isinstance(item["collection"], str)
