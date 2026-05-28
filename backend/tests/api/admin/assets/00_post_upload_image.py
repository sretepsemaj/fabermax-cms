from __future__ import annotations

from pathlib import Path

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.assets.asset_contract import assert_asset_data
from tests.api.admin.assets.assets_state import STATE_PATH, write_assets_state


# From backend, run:
# python3 -m tests.api.admin.assets.00_post_upload_image

BASE = get_base_url()
TIMEOUT = 20
ADMIN_RESOURCE = "admin.assets"
TESTS_ROOT = Path(__file__).resolve().parents[3]
FIXTURE_IMAGE = TESTS_ROOT / "fixtures" / "assets" / "images" / "test_image.png"


def main() -> None:
    assert FIXTURE_IMAGE.exists(), f"Missing fixture image: {FIXTURE_IMAGE}"
    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN POST UPLOAD IMAGE ASSET")
    with FIXTURE_IMAGE.open("rb") as image_file:
        res = session.post(
            f"{BASE}/api/admin/v1/assets/upload",
            files={"file": ("test_image.png", image_file, "image/png")},
            data={
                "title": "Agent Test Asset Upload",
                "description": "Agent test asset upload body",
                "collection": "agent-tests",
                "category": "contract",
                "tags": "agent,contract",
                "materials": "png,test",
                "status": "draft",
                "is_featured": "false",
                "asset_role": "gallery_image",
            },
            timeout=TIMEOUT,
        )
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="create")
    asset = assert_asset_data(body)
    assert asset["title"] == "Agent Test Asset Upload"
    assert asset["status"] == "draft"
    assert asset["is_featured"] is False
    assert asset["asset_role"] == "gallery_image"

    state = {
        "asset": {
            "file_key": asset["file_key"],
            "file_path": asset["file_path"],
            "thumb_path": asset["thumb_path"],
            "title": asset["title"],
        }
    }
    write_assets_state(state)

    print(f"AGENT CHECK: wrote assets state to {STATE_PATH}")
    print("AGENT CHECK: upload response uses data.asset")
    log("ADMIN ASSETS POST UPLOAD PASSED")


if __name__ == "__main__":
    main()
