from __future__ import annotations

import base64
import time
from typing import Any

import os

import requests

from tests.api._helpers import (
    assert_api_list_data,
    assert_api_success,
    log,
    print_body,
)
from tests.api.admin.assets.assets_state import STATE_PATH, write_assets_state


# From backend, run:
# python3 -m tests.api.assets.admin.test_assets_cru

BASE = os.getenv("BASE", "http://localhost:4000")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin")
TIMEOUT = 10
RESOURCE = "admin.assets"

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

PNG_BYTES = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/p9sAAAAASUVORK5CYII="
)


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
    assert isinstance(asset["is_deleted"], bool)


def assert_asset_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "asset response data must be an object"
    assert "asset" in data, "asset response data must contain asset"

    asset = data["asset"]
    assert isinstance(asset, dict), "data.asset must be an object"
    return asset


def login() -> requests.Session:
    session = requests.Session()

    log("ADMIN LOGIN")
    res = session.post(
        f"{BASE}/api/admin/v1/auth/login",
        json={"username": ADMIN_USERNAME, "password": ADMIN_PASSWORD},
        timeout=TIMEOUT,
    )
    print_body(res)
    assert res.status_code == 200, f"Login failed: {res.status_code} -> {res.text}"

    return session


def main() -> None:
    session = login()
    stamp = int(time.time())

    title = f"Agent Asset CRU {stamp}"
    updated_title = f"Agent Asset CRU Updated {stamp}"

    log("ADMIN UPLOAD PUBLISHED FEATURED ASSET")
    res = session.post(
        f"{BASE}/api/admin/v1/assets/upload",
        files={"file": ("agent-asset.png", PNG_BYTES, "image/png")},
        data={
            "title": title,
            "description": "Agent asset upload body",
            "collection": "agent-tests",
            "category": "contract",
            "tags": "agent,contract",
            "materials": "png,test",
            "status": "published",
            "is_featured": "true",
            "asset_role": "gallery_image",
        },
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="create")
    asset = assert_asset_data(body)
    assert_asset_contract(asset)
    assert asset["title"] == title
    assert asset["status"] == "published"
    assert asset["is_featured"] is True

    file_key = asset["file_key"]

    log("ADMIN LIST SHOWS CREATED ASSET")
    res = session.get(f"{BASE}/api/admin/v1/assets/", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="list")
    assets = assert_api_list_data(body)
    file_keys = [item["file_key"] for item in assets]
    assert file_key in file_keys, "Admin asset list should include uploaded asset"

    print("AGENT CHECK: admin asset list uses data.items and meta.count")

    log("ADMIN GET ASSET BY FILE KEY")
    res = session.get(f"{BASE}/api/admin/v1/assets/{file_key}", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="get")
    fetched_asset = assert_asset_data(body)
    assert_asset_contract(fetched_asset)
    assert fetched_asset["file_key"] == file_key

    print("AGENT CHECK: admin asset get uses data.asset")

    log("ADMIN UPDATE ASSET METADATA")
    res = session.post(
        f"{BASE}/api/admin/v1/assets/{file_key}/save",
        data={
            "title": updated_title,
            "description": "Agent asset updated body",
            "price": "42",
            "category": "contract-updated",
            "collection": "agent-tests",
            "tags": "agent,contract,updated",
            "materials": "png,test,updated",
            "status": "published",
            "is_featured": "true",
            "asset_role": "gallery_image",
        },
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="update")
    updated_asset = assert_asset_data(body)
    assert_asset_contract(updated_asset)
    assert updated_asset["file_key"] == file_key
    assert updated_asset["title"] == updated_title
    assert updated_asset["status"] == "published"
    assert updated_asset["is_featured"] is True
    assert "updated" in updated_asset["tags"]

    state = {
        "created_at": stamp,
        "asset": {
            "file_key": file_key,
            "title": updated_title,
        },
    }
    write_assets_state(state)

    print(f"AGENT CHECK: wrote shared assets state to {STATE_PATH}")
    log("ADMIN ASSETS CREATE READ UPDATE PASSED")


if __name__ == "__main__":
    main()

