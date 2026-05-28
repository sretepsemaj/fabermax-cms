from __future__ import annotations

import requests

from tests.api._helpers import (
    assert_api_list_data,
    assert_api_success,
    get_base_url,
    log,
    print_body,
)
from tests.api.admin.assets.assets_state import read_assets_state
from tests.api.public.assets.contract import assert_asset_contract


# Requires admin/assets/03_post_update_image.py first.
# From backend, run:
# python3 -m tests.api.public.assets.test_get_featured_images

BASE = get_base_url()
TIMEOUT = 10
PUBLIC_RESOURCE = "public.assets"


def main() -> None:
    state = read_assets_state()
    assert state is not None, (
        "No assets state found. Run this first:\n"
        "python3 -m tests.api.admin.assets.00_post_upload_image"
    )
    assert "expected_updated_asset" in state, (
        "No expected updated asset found. Run this first:\n"
        "python3 -m tests.api.admin.assets.03_post_update_image"
    )

    file_key = state["asset"]["file_key"]

    log("PUBLIC GET FEATURED IMAGE ASSETS")
    res = requests.get(
        f"{BASE}/api/public/v1/assets/featured",
        params={"limit": 12},
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=PUBLIC_RESOURCE, action="list")
    assets = assert_api_list_data(body)

    for asset in assets:
        assert_asset_contract(asset)
        assert asset["status"] == "published"
        assert asset["is_featured"] is True
        assert asset["is_deleted"] is False

    matching = [asset for asset in assets if asset["file_key"] == file_key]
    assert matching, "Featured assets should include featured test asset"
    assert len(assets) <= 12

    print("AGENT CHECK: featured assets use ok/data/meta/error and data.items")
    print("AGENT CHECK: featured assets include the published featured test asset")
    log("PUBLIC ASSETS GET FEATURED PASSED")


if __name__ == "__main__":
    main()
