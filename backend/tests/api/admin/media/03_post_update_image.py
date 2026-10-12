from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.media.media_contract import assert_media_data
from tests.api.admin.media.media_state import (
    STATE_PATH,
    read_media_state,
    write_media_state,
)

# From backend, run:
# python3 -m tests.api.admin.media.03_post_update_image

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.media"
TEST_UPDATE_PAYLOAD = {
    "title": "Agent Test Media Published",
    "description": "Agent test media published and featured for public verification.",
    "price": "42",
    "category": "contract-updated",
    "collection": "agent-tests",
    "tags": "agent,contract,updated",
    "materials": "png,test,updated",
    "status": "published",
    "is_featured": "true",
    "media_role": "gallery_image",
}
EXPECTED_UPDATED_VALUES = {
    "title": "Agent Test Media Published",
    "description": "Agent test media published and featured for public verification.",
    "price": "42",
    "category": "contract-updated",
    "collection": "agent-tests",
    "tags": ["agent", "contract", "updated"],
    "materials": ["png", "test", "updated"],
    "status": "published",
    "is_featured": True,
    "media_role": "gallery_image",
}


def main() -> None:
    state = read_media_state()
    assert state is not None, (
        "No media state found. Run this first:\n"
        "python3 -m tests.api.admin.media.00_post_upload_image"
    )

    file_key = state["media"]["file_key"]
    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN POST UPDATE IMAGE MEDIA")
    res = session.post(
        f"{BASE}/api/admin/v1/media/{file_key}/save",
        data=TEST_UPDATE_PAYLOAD,
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
    media = assert_media_data(body)
    assert media["file_key"] == file_key

    for key, expected_value in EXPECTED_UPDATED_VALUES.items():
        assert media[key] == expected_value, f"Expected {key} to equal updated value"

    state["expected_updated_media"] = EXPECTED_UPDATED_VALUES
    state["media"].update(
        {
            "title": media["title"],
            "status": media["status"],
            "is_featured": media["is_featured"],
        }
    )
    write_media_state(state)

    print("AGENT CHECK: admin media update publishes and features the test media")
    print(f"AGENT CHECK: updated media state at {STATE_PATH}")
    log("ADMIN MEDIA POST UPDATE PASSED")


if __name__ == "__main__":
    main()
