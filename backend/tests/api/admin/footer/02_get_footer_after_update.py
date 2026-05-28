from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.footer.footer_contract import assert_footer_data
from tests.api.admin.footer.footer_state import read_footer_state


# From backend, run:
# python3 -m tests.api.admin.footer.02_get_footer_after_update

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.footer"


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

    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET FOOTER AFTER UPDATE")
    res = session.get(f"{BASE}/api/admin/v1/footer", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    footer = assert_footer_data(body)

    for key, expected_value in state["expected_updated_footer"].items():
        assert footer[key] == expected_value, f"Expected {key} to match updated footer"

    print("AGENT CHECK: admin get reflects updated footer values")
    log("ADMIN FOOTER GET AFTER UPDATE PASSED")


if __name__ == "__main__":
    main()
