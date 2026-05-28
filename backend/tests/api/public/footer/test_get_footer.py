from __future__ import annotations

import requests

from tests.api._helpers import assert_api_success, get_base_url, log, print_body
from tests.api.admin.footer.footer_state import read_footer_state
from tests.api.public.footer.contract import assert_footer_contract


# Requires admin/footer/01_put_update_footer.py first.
# From backend, run:
# python3 -m tests.api.public.footer.test_get_footer

BASE = get_base_url()
TIMEOUT = 10
PUBLIC_RESOURCE = "public.footer"


def main() -> None:
    state = read_footer_state()
    assert state is not None, (
        "No footer state found. Run this first:\n"
        "python3 -m tests.api.admin.footer.00_get_footer"
    )
    assert "expected_updated_footer" in state, (
        "No expected updated footer found. Run this first:\n"
        "python3 -m tests.api.admin.footer.01_put_update_footer"
    )

    log("PUBLIC GET FOOTER")
    res = requests.get(f"{BASE}/api/public/v1/footer", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=PUBLIC_RESOURCE, action="get")
    footer = body["data"]
    assert isinstance(footer, dict), "public footer response data must be an object"
    assert_footer_contract(footer)

    for key, expected_value in state["expected_updated_footer"].items():
        assert footer[key] == expected_value, f"Expected public {key} to reflect admin update"

    print("AGENT CHECK: public footer get uses ok/data/meta/error")
    print("AGENT CHECK: public footer reflects the admin update")
    log("PUBLIC FOOTER GET PASSED")


if __name__ == "__main__":
    main()
