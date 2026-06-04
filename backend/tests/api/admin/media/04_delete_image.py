from __future__ import annotations

from tests.api._helpers import (
    assert_api_error,
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.media.media_contract import assert_media_contract
from tests.api.admin.media.media_state import clear_media_state, read_media_state


# From backend, run:
# python3 -m tests.api.admin.media.04_delete_image

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.media"


def main() -> None:
    state = read_media_state()
    assert state is not None, (
        "No media state found. Run this first:\n"
        "python3 -m tests.api.admin.media.00_post_upload_image"
    )

    file_key = state["media"]["file_key"]
    file_path = state["media"]["file_path"]
    thumb_path = state["media"]["thumb_path"]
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

        log("ADMIN DELETE IMAGE MEDIA")
        res = session.delete(f"{BASE}/api/admin/v1/media/{file_key}", timeout=TIMEOUT)
        print_body(res)

        body = assert_api_success(res, resource=ADMIN_RESOURCE, action="delete")
        data = body["data"]
        assert isinstance(data, dict), "delete data must be an object"
        assert data["deleted"] is True
        assert data["soft_deleted"] is True
        assert data["file_key"] == file_key
        assert isinstance(data["media"], dict)
        assert_media_contract(data["media"])
        assert data["media"]["is_deleted"] is True

        print("AGENT CHECK: delete response uses data.deleted, data.soft_deleted, data.file_key")

        log("ADMIN GET DELETED IMAGE MEDIA RETURNS AGENT ERROR")
        res = session.get(f"{BASE}/api/admin/v1/media/{file_key}", timeout=TIMEOUT)
        print_body(res)

        assert_api_error(
            res,
            resource=ADMIN_RESOURCE,
            action="get",
            code="ADMIN_MEDIA_NOT_FOUND",
            status_code=404,
        )

        print("AGENT CHECK: deleted media returns ADMIN_MEDIA_NOT_FOUND without detail wrapper")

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
        clear_media_state()

    log("ADMIN MEDIA DELETE PASSED")


if __name__ == "__main__":
    main()
