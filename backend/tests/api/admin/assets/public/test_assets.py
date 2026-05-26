from __future__ import annotations

from typing import Any

import os

import requests

from tests.api._helpers import (
    assert_api_list_data,
    assert_api_success,
    log,
    print_body,
)
from tests.api.admin.assets.assets_state import read_assets_state


# From backend, run:
# python3 -m tests.api.assets.public.test_assets

BASE = os.getenv("BASE", "http://localhost:4000")
TIMEOUT = 10
RESOURCE = "public.assets"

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
    assert isinstance(asset["asset_type"], str)
    assert isinstance(asset["asset_role"], str)
    assert isinstance(asset["status"], str)
    assert isinstance(asset["is_featured"], bool)
    assert isinstance(asset["file_path"], str)
    assert asset["thumb_path"] is None or isinstance(asset["thumb_path"], str)
    assert isinstance(asset["tags"], list)
    assert isinstance(asset["materials"], list)
    assert asset["is_deleted"] is False, "Public assets should not expose deleted assets"


def main() -> None:
    state = read_assets_state()

    log("PUBLIC ASSET LIST RETURNS STABLE AGENT ENVELOPE")
    res = requests.get(f"{BASE}/api/public/v1/assets", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="list")
    assets = assert_api_list_data(body)

    for asset in assets:
        assert_asset_contract(asset)

    print("AGENT CHECK: public assets list uses ok/data/meta/error")
    print("AGENT CHECK: public assets list payload always uses data.items")
    print("AGENT CHECK: public assets meta.count matches len(data.items)")

    if state is not None:
        file_key = state["asset"]["file_key"]
        file_keys = [asset["file_key"] for asset in assets]
        assert file_key in file_keys, "Seeded published asset should appear in public list"
        print("AGENT CHECK: seeded published asset appears in public assets list")

    log("PUBLIC FEATURED ASSET LIST RETURNS SAME LIST CONTRACT")
    res = requests.get(
        f"{BASE}/api/public/v1/assets/featured",
        params={"limit": 12},
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="list")
    featured_assets = assert_api_list_data(body)

    for asset in featured_assets:
        assert_asset_contract(asset)
        assert asset["status"] == "published", "Featured public assets must be published"
        assert asset["is_featured"] is True, "Featured public assets must be featured"

    assert len(featured_assets) <= 12

    if state is not None:
        file_key = state["asset"]["file_key"]
        featured_file_keys = [asset["file_key"] for asset in featured_assets]
        assert file_key in featured_file_keys, "Seeded featured asset should appear in featured list"
        print("AGENT CHECK: seeded featured asset appears in public featured assets list")

    print("AGENT CHECK: featured assets use the same envelope and data.items shape")
    print("AGENT CHECK: featured assets respect the requested limit")

    log("PUBLIC ASSETS AGENT CONTRACT PASSED")


if __name__ == "__main__":
    main()
