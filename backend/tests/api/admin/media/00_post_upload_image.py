from __future__ import annotations

from pathlib import Path

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.media.media_contract import assert_media_data
from tests.api.admin.media.media_state import STATE_PATH, write_media_state


# From backend, run:
# python3 -m tests.api.admin.media.00_post_upload_image

BASE = get_base_url()
TIMEOUT = 20
ADMIN_RESOURCE = "admin.media"
TESTS_ROOT = Path(__file__).resolve().parents[3]
FIXTURE_IMAGE = TESTS_ROOT / "fixtures" / "media" / "images" / "test_image.png"


def main() -> None:
    assert FIXTURE_IMAGE.exists(), f"Missing fixture image: {FIXTURE_IMAGE}"
    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN POST UPLOAD IMAGE MEDIA")
    with FIXTURE_IMAGE.open("rb") as image_file:
        res = session.post(
            f"{BASE}/api/admin/v1/media/upload",
            files={"file": ("test_image.png", image_file, "image/png")},
            data={
                "title": "Agent Test Media Upload",
                "description": "Agent test media upload body",
                "collection": "agent-tests",
                "category": "contract",
                "tags": "agent,contract",
                "materials": "png,test",
                "status": "draft",
                "is_featured": "false",
                "media_role": "gallery_image",
            },
            timeout=TIMEOUT,
        )
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="create")
    media = assert_media_data(body)
    assert media["title"] == "Agent Test Media Upload"
    assert media["status"] == "draft"
    assert media["is_featured"] is False
    assert media["media_role"] == "gallery_image"

    state = {
        "media": {
            "file_key": media["file_key"],
            "file_path": media["file_path"],
            "thumb_path": media["thumb_path"],
            "title": media["title"],
        }
    }
    write_media_state(state)

    print(f"AGENT CHECK: wrote media state to {STATE_PATH}")
    print("AGENT CHECK: upload response uses data.media")
    log("ADMIN MEDIA POST UPLOAD PASSED")


if __name__ == "__main__":
    main()
