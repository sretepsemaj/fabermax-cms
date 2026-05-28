from __future__ import annotations

from typing import Any


EXPECTED_ASSET_KEYS = {
    "id",
    "file_key",
    "asset_type",
    "asset_role",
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


def assert_asset_contract(asset: dict[str, Any]) -> None:
    missing = EXPECTED_ASSET_KEYS - set(asset.keys())
    assert not missing, f"Missing asset keys: {missing}"

    assert asset["id"] is None or isinstance(asset["id"], str)
    assert isinstance(asset["file_key"], str)
    assert asset["file_key"], "file_key must not be empty"
    assert isinstance(asset["asset_type"], str)
    assert isinstance(asset["asset_role"], str)
    assert isinstance(asset["status"], str)
    assert isinstance(asset["is_featured"], bool)
    assert isinstance(asset["file_path"], str)
    assert asset["file_path"].startswith("/media/")
    assert asset["thumb_path"] is None or isinstance(asset["thumb_path"], str)
    if asset["thumb_path"] is not None:
        assert asset["thumb_path"].startswith("/media/")
    assert asset["title"] is None or isinstance(asset["title"], str)
    assert asset["description"] is None or isinstance(asset["description"], str)
    assert asset["price"] is None or isinstance(asset["price"], str)
    assert asset["collection"] is None or isinstance(asset["collection"], str)
    assert asset["category"] is None or isinstance(asset["category"], str)
    assert asset["slug"] is None or isinstance(asset["slug"], str)
    assert asset["sort_order"] is None or isinstance(asset["sort_order"], int)
    assert isinstance(asset["tags"], list)
    assert isinstance(asset["materials"], list)
    assert isinstance(asset["is_deleted"], bool)


def assert_asset_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "asset response data must be an object"
    assert "asset" in data, "asset response data must contain asset"

    asset = data["asset"]
    assert isinstance(asset, dict), "data.asset must be an object"
    assert_asset_contract(asset)
    return asset
