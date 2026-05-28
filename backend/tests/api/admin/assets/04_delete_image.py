from __future__ import annotations

from tests.api._helpers import (
    assert_api_error,
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.assets.asset_contract import assert_asset_contract
from tests.api.admin.assets.assets_state import clear_assets_state, read_assets_state


# From backend, run:
# python3 -m tests.api.admin.assets.04_delete_image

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
    file_path = state["asset"]["file_path"]
    thumb_path = state["asset"]["thumb_path"]
    session = login_admin(base=BASE, timeout=TIMEOUT)

    try:
        log("ADMIN VERIFY IMAGE MEDIA FILES EXIST BEFORE DELETE")
        res = session.get(f"{BASE}{file_path}", timeout=TIMEOUT)
        assert res.status_code == 200, f"Expected media file before delete: {res.status_code}"
        if thumb_path:
            res = session.get(f"{BASE}{thumb_path}", timeout=TIMEOUT)
            assert res.status_code == 200, (
                f"Expected thumb media file before delete: {res.status_code}"
            )
        print("AGENT CHECK: uploaded media files exist before delete")

        log("ADMIN DELETE IMAGE ASSET")
        res = session.delete(f"{BASE}/api/admin/v1/assets/{file_key}", timeout=TIMEOUT)
        print_body(res)

        body = assert_api_success(res, resource=ADMIN_RESOURCE, action="delete")
        data = body["data"]
        assert isinstance(data, dict), "delete data must be an object"
        assert data["deleted"] is True
        assert data["soft_deleted"] is True
        assert data["file_key"] == file_key
        assert isinstance(data["asset"], dict)
        assert_asset_contract(data["asset"])
        assert data["asset"]["is_deleted"] is True

        print("AGENT CHECK: delete response uses data.deleted, data.soft_deleted, data.file_key")

        log("ADMIN GET DELETED IMAGE ASSET RETURNS AGENT ERROR")
        res = session.get(f"{BASE}/api/admin/v1/assets/{file_key}", timeout=TIMEOUT)
        print_body(res)

        assert_api_error(
            res,
            resource=ADMIN_RESOURCE,
            action="get",
            code="ADMIN_ASSET_NOT_FOUND",
            status_code=404,
        )

        print("AGENT CHECK: deleted asset returns ADMIN_ASSET_NOT_FOUND without detail wrapper")

        log("ADMIN VERIFY IMAGE MEDIA FILES ARE REMOVED AFTER DELETE")
        res = session.get(f"{BASE}{file_path}", timeout=TIMEOUT)
        assert res.status_code == 404, f"Expected media file removal after delete: {res.status_code}"
        if thumb_path:
            res = session.get(f"{BASE}{thumb_path}", timeout=TIMEOUT)
            assert res.status_code == 404, (
                f"Expected thumb media file removal after delete: {res.status_code}"
            )
        print("AGENT CHECK: delete removes generated media files from disk")
    finally:
        clear_assets_state()

    log("ADMIN ASSETS DELETE PASSED")


if __name__ == "__main__":
    main()
