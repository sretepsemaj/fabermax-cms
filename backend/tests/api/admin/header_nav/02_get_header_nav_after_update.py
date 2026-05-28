from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.header_nav.header_nav_contract import assert_header_nav_data
from tests.api.admin.header_nav.header_nav_state import read_header_nav_state


# From backend, run:
# python3 -m tests.api.admin.header_nav.02_get_header_nav_after_update

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.header_nav"


def main() -> None:
    state = read_header_nav_state()
    assert state is not None, (
        "No header nav state found. Run this first:\n"
        "python3 -m tests.api.admin.header_nav.00_get_header_nav"
    )
    assert "expected_updated_header_nav" in state, (
        "No expected updated header nav found. Run this first:\n"
        "python3 -m tests.api.admin.header_nav.01_put_update_header_nav"
    )

    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET HEADER NAV AFTER UPDATE")
    res = session.get(f"{BASE}/api/admin/v1/header-nav", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    header_nav = assert_header_nav_data(body)

    for key, expected_value in state["expected_updated_header_nav"].items():
        assert header_nav[key] == expected_value, f"Expected {key} to match updated header nav"

    print("AGENT CHECK: admin get reflects updated header nav values")
    log("ADMIN HEADER NAV GET AFTER UPDATE PASSED")


if __name__ == "__main__":
    main()
