from __future__ import annotations

import requests

from tests.api._helpers import (
    assert_api_list_data,
    assert_api_success,
    get_base_url,
    log,
    print_body,
)
from tests.api.admin.media.media_state import read_media_state
from tests.api.public.media.contract import assert_media_contract


# Requires admin/media/03_post_update_image.py first.
# From backend, run:
# python3 -m tests.api.public.media.test_get_list_images

BASE = get_base_url()
TIMEOUT = 10
PUBLIC_RESOURCE = "public.media"


def main() -> None:
    state = read_media_state()
    assert state is not None, (
        "No media state found. Run this first:\n"
        "python3 -m tests.api.admin.media.00_post_upload_image"
    )
    assert "expected_updated_media" in state, (
        "No expected updated media found. Run this first:\n"
        "python3 -m tests.api.admin.media.03_post_update_image"
    )

    file_key = state["media"]["file_key"]

    log("PUBLIC GET LIST IMAGE MEDIA")
    res = requests.get(
        f"{BASE}/api/public/v1/media",
        params={"media_role": "gallery_image", "collection": "agent-tests"},
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=PUBLIC_RESOURCE, action="list")
    media_items = assert_api_list_data(body)

    for media in media_items:
        assert_media_contract(media)
        assert media["is_deleted"] is False
        assert media["status"] == "published"

    matching = [media for media in media_items if media["file_key"] == file_key]
    assert matching, "Public media list should include published test media"

    media = matching[0]
    for key, expected_value in state["expected_updated_media"].items():
        assert media[key] == expected_value, f"Expected public {key} to reflect admin update"

    print("AGENT CHECK: public media list uses ok/data/meta/error")
    print("AGENT CHECK: public media list includes the published updated test media")
    log("PUBLIC MEDIA GET LIST PASSED")


if __name__ == "__main__":
    main()
