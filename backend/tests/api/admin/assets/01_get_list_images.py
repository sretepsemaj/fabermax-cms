from __future__ import annotations

from tests.api._helpers import (
    assert_api_list_data,
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.assets.asset_contract import assert_asset_contract
from tests.api.admin.assets.assets_state import read_assets_state


# From backend, run:
# python3 -m tests.api.admin.assets.01_get_list_images

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.assets"


def main() -> None:
    state = read_assets_state()
    assert state is not None, (
        "No assets state found. Run this first:\n"
        "python3 -m tests.api.admin.assets.00_post_upload_image"
    )

    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET LIST IMAGE ASSETS")
    res = session.get(f"{BASE}/api/admin/v1/assets", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="list")
    assets = assert_api_list_data(body)

    for asset in assets:
        assert_asset_contract(asset)

    file_keys = [asset["file_key"] for asset in assets]
    assert state["asset"]["file_key"] in file_keys, "Admin asset list should include uploaded asset"

    print("AGENT CHECK: admin asset list uses data.items and meta.count")
    print("AGENT CHECK: admin asset list includes asset created by 00_post_upload_image")
    log("ADMIN ASSETS GET LIST PASSED")


if __name__ == "__main__":
    main()
