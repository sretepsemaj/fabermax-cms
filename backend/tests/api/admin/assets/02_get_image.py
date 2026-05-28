from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.assets.asset_contract import assert_asset_data
from tests.api.admin.assets.assets_state import read_assets_state


# From backend, run:
# python3 -m tests.api.admin.assets.02_get_image

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.assets"


def main() -> None:
    state = read_assets_state()
    assert state is not None, (
        "No assets state found. Run this first:\n"
        "python3 -m tests.api.admin.assets.00_post_upload_image"
    )

    file_key = state["asset"]["file_key"]
    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET IMAGE ASSET BY FILE KEY")
    res = session.get(f"{BASE}/api/admin/v1/assets/{file_key}", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    asset = assert_asset_data(body)
    assert asset["file_key"] == file_key

    print("AGENT CHECK: admin asset get uses data.asset")
    log("ADMIN ASSETS GET IMAGE PASSED")


if __name__ == "__main__":
    main()
