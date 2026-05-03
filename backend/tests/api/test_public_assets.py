# from cd backend run... python3 -m tests.api.test_public_assets

import requests

from tests._helpers import log, assert_ok, print_body, print_schema

BASE = "http://localhost:4000"


def assert_public_asset_contract(item: dict) -> None:
    assert isinstance(item["id"], str)
    assert isinstance(item["file_key"], str)

    assert item["asset_type"] in {"image", "video", "pdf"}
    assert item["asset_role"] in {
        "gallery_image",
        "content_image",
        "profile_image",
    }

    assert item["status"] == "published"
    assert item["is_deleted"] is False

    assert isinstance(item["is_featured"], bool)

    assert isinstance(item["file_path"], str)
    assert item["thumb_path"] is None or isinstance(item["thumb_path"], str)

    assert item["collection"] is None or isinstance(item["collection"], str)
    assert item["category"] is None or isinstance(item["category"], str)
    assert item["slug"] is None or isinstance(item["slug"], str)

    assert isinstance(item["title"], str)
    assert isinstance(item["description"], str)
    assert item["price"] is None or isinstance(item["price"], str)

    assert isinstance(item["tags"], list)
    assert isinstance(item["materials"], list)


# 1. Public List
log("PUBLIC LIST")
res = requests.get(f"{BASE}/api/assets")
assert_ok(res)
assets = res.json()
print_body(res)

assert isinstance(assets, list)

log("PUBLIC LIST SCHEMA")
if assets:
    print_schema(assets[0])

for item in assets:
    assert_public_asset_contract(item)


# 2. Public Featured
log("PUBLIC FEATURED")
res = requests.get(f"{BASE}/api/assets/featured")
assert_ok(res)
featured = res.json()
print_body(res)

assert isinstance(featured, list)

log("PUBLIC FEATURED SCHEMA")
if featured:
    print_schema(featured[0])

for item in featured:
    assert_public_asset_contract(item)
    assert item["is_featured"] is True


# 3. Public Featured Limit
log("PUBLIC FEATURED LIMIT")
res = requests.get(f"{BASE}/api/assets/featured", params={"limit": 1})
assert_ok(res)
limited = res.json()
print_body(res)

assert isinstance(limited, list)
assert len(limited) <= 1

for item in limited:
    assert_public_asset_contract(item)
    assert item["is_featured"] is True


log("PUBLIC ASSET API CONTRACT PASSED")