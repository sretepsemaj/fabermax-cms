from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.assets.asset_contract import assert_asset_data
from tests.api.admin.assets.assets_state import STATE_PATH, read_assets_state, write_assets_state


# From backend, run:
# python3 -m tests.api.admin.assets.03_post_update_image

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.assets"
TEST_UPDATE_PAYLOAD = {
    "title": "Agent Test Asset Published",
    "description": "Agent test asset published and featured for public verification.",
    "price": "42",
    "category": "contract-updated",
    "collection": "agent-tests",
    "tags": "agent,contract,updated",
    "materials": "png,test,updated",
    "status": "published",
    "is_featured": "true",
    "asset_role": "gallery_image",
}
EXPECTED_UPDATED_VALUES = {
    "title": "Agent Test Asset Published",
    "description": "Agent test asset published and featured for public verification.",
    "price": "42",
    "category": "contract-updated",
    "collection": "agent-tests",
    "tags": ["agent", "contract", "updated"],
    "materials": ["png", "test", "updated"],
    "status": "published",
    "is_featured": True,
    "asset_role": "gallery_image",
}


def main() -> None:
    state = read_assets_state()
    assert state is not None, (
        "No assets state found. Run this first:\n"
        "python3 -m tests.api.admin.assets.00_post_upload_image"
    )

    file_key = state["asset"]["file_key"]
    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN POST UPDATE IMAGE ASSET")
    res = session.post(
        f"{BASE}/api/admin/v1/assets/{file_key}/save",
        data=TEST_UPDATE_PAYLOAD,
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
    asset = assert_asset_data(body)
    assert asset["file_key"] == file_key

    for key, expected_value in EXPECTED_UPDATED_VALUES.items():
        assert asset[key] == expected_value, f"Expected {key} to equal updated value"

    state["expected_updated_asset"] = EXPECTED_UPDATED_VALUES
    state["asset"].update(
        {
            "title": asset["title"],
            "status": asset["status"],
            "is_featured": asset["is_featured"],
        }
    )
    write_assets_state(state)

    print("AGENT CHECK: admin asset update publishes and features the test asset")
    print(f"AGENT CHECK: updated assets state at {STATE_PATH}")
    log("ADMIN ASSETS POST UPDATE PASSED")


if __name__ == "__main__":
    main()
