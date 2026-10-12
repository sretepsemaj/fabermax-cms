from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.site_profile.site_profile_contract import assert_site_profile_data
from tests.api.admin.site_profile.site_profile_state import (
    STATE_PATH,
    write_site_profile_state,
)

# From backend, run:
# python3 -m tests.api.admin.site_profile.00_get_site_profile

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.site_profile"



def main() -> None:
    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET SITE PROFILE")
    res = session.get(f"{BASE}/api/admin/v1/site-profile", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    original_profile = assert_site_profile_data(body)

    write_site_profile_state({"original_profile": original_profile})

    print("AGENT CHECK: admin site profile get uses ok/data/meta/error")
    print(f"AGENT CHECK: wrote original site profile state to {STATE_PATH}")
    log("ADMIN SITE PROFILE GET PASSED")


if __name__ == "__main__":
    main()
