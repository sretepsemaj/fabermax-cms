from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.header_nav.header_nav_contract import assert_header_nav_data
from tests.api.admin.header_nav.header_nav_state import (
    STATE_PATH,
    write_header_nav_state,
)

# From backend, run:
# python3 -m tests.api.admin.header_nav.00_get_header_nav

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.header_nav"


def main() -> None:
    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET HEADER NAV")
    res = session.get(f"{BASE}/api/admin/v1/header-nav", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    original_header_nav = assert_header_nav_data(body)

    write_header_nav_state({"original_header_nav": original_header_nav})

    print("AGENT CHECK: admin header nav get uses ok/data/meta/error")
    print(f"AGENT CHECK: wrote original header nav state to {STATE_PATH}")
    log("ADMIN HEADER NAV GET PASSED")


if __name__ == "__main__":
    main()
