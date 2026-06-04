from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.media.media_contract import assert_media_data
from tests.api.admin.media.media_state import read_media_state


# From backend, run:
# python3 -m tests.api.admin.media.02_get_image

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
    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET IMAGE MEDIA BY FILE KEY")
    res = session.get(f"{BASE}/api/admin/v1/media/{file_key}", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    media = assert_media_data(body)
    assert media["file_key"] == file_key

    print("AGENT CHECK: admin media get uses data.media")
    log("ADMIN MEDIA GET IMAGE PASSED")


if __name__ == "__main__":
    main()
