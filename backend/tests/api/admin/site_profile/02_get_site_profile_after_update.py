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
)
from tests.api.admin.site_profile.site_profile_state import read_site_profile_state


# From backend, run:
# python3 -m tests.api.admin.site_profile.02_get_site_profile_after_update

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.site_profile"



def main() -> None:
    state = read_site_profile_state()
    assert state is not None, (
        "No site profile state found. Run this first:\n"
        "python3 -m tests.api.admin.site_profile.00_get_site_profile"
    )
    assert "expected_updated_profile" in state, (
        "No expected updated site profile found. Run this first:\n"
        "python3 -m tests.api.admin.site_profile.01_post_update_site_profile"
    )

    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET SITE PROFILE AFTER UPDATE")
    res = session.get(f"{BASE}/api/admin/v1/site-profile", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    site_profile = assert_site_profile_data(body)
    assert_site_profile_matches_payload(site_profile, state["expected_updated_profile"])

    print("AGENT CHECK: admin get reflects updated site profile values")
    log("ADMIN SITE PROFILE GET AFTER UPDATE PASSED")


if __name__ == "__main__":
    main()
