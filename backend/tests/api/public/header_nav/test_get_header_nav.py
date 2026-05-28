from __future__ import annotations

import requests

from tests.api._helpers import assert_api_success, get_base_url, log, print_body
from tests.api.admin.header_nav.header_nav_state import read_header_nav_state
from tests.api.public.header_nav.contract import assert_header_nav_contract


# Requires admin/header_nav/01_put_update_header_nav.py first.
# From backend, run:
# python3 -m tests.api.public.header_nav.test_get_header_nav

BASE = get_base_url()
TIMEOUT = 10
PUBLIC_RESOURCE = "public.header_nav"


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

    log("PUBLIC GET HEADER NAV")
    res = requests.get(f"{BASE}/api/public/v1/navigation/header/header-nav", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=PUBLIC_RESOURCE, action="get")
    header_nav = body["data"]
    assert isinstance(header_nav, dict), "public header nav response data must be an object"
    assert_header_nav_contract(header_nav)

    for key, expected_value in state["expected_updated_header_nav"].items():
        assert header_nav[key] == expected_value, f"Expected public {key} to reflect admin update"

    print("AGENT CHECK: public header nav get uses ok/data/meta/error")
    print("AGENT CHECK: public header nav reflects the admin update")
    log("PUBLIC HEADER NAV GET PASSED")


if __name__ == "__main__":
    main()
