from __future__ import annotations

from tests.api._helpers import (
    assert_api_list_data,
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.media.media_contract import assert_media_contract
from tests.api.admin.media.media_state import read_media_state


# From backend, run:
# python3 -m tests.api.admin.media.01_get_list_images

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.media"


def main() -> None:
    state = read_media_state()
    assert state is not None, (
        "No media state found. Run this first:\n"
        "python3 -m tests.api.admin.media.00_post_upload_image"
    )

    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET LIST IMAGE MEDIA")
    res = session.get(f"{BASE}/api/admin/v1/media", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="list")
    media_items = assert_api_list_data(body)

    for media in media_items:
        assert_media_contract(media)

    file_keys = [media["file_key"] for media in media_items]
    assert state["media"]["file_key"] in file_keys, "Admin media list should include uploaded media"

    print("AGENT CHECK: admin media list uses data.items and meta.count")
    print("AGENT CHECK: admin media list includes media created by 00_post_upload_image")
    log("ADMIN MEDIA GET LIST PASSED")


if __name__ == "__main__":
    main()
