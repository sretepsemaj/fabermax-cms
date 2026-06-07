from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.site_profile.site_profile_contract import (
    assert_site_profile_data,
    assert_site_profile_matches_payload,
    site_profile_update_payload,
)
from tests.api.admin.site_profile.site_profile_state import (
    clear_site_profile_state,
    read_site_profile_state,
)


# From backend, run:
# python3 -m tests.api.admin.site_profile.03_restore_site_profile

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.site_profile"



def main() -> None:
    state = read_site_profile_state()
    assert state is not None, (
        "No site profile state found. Run this first:\n"
        "python3 -m tests.api.admin.site_profile.00_get_site_profile"
    )
    assert "original_profile" in state, "Site profile state is missing original_profile"

    session = login_admin(base=BASE, timeout=TIMEOUT)
    restore_payload = site_profile_update_payload(state["original_profile"])

    try:
        log("ADMIN RESTORE ORIGINAL SITE PROFILE")
        res = session.post(f"{BASE}/api/admin/v1/site-profile", json=restore_payload, timeout=TIMEOUT)
        print_body(res)

        body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
        restored_profile = assert_site_profile_data(body)
        assert_site_profile_matches_payload(restored_profile, restore_payload)

        print("AGENT CHECK: admin restore reapplies original singleton site profile")
    finally:
        clear_site_profile_state()

    log("ADMIN SITE PROFILE RESTORE PASSED")


if __name__ == "__main__":
    main()
