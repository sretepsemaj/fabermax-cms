from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.footer.footer_contract import assert_footer_data
from tests.api.admin.footer.footer_state import STATE_PATH, write_footer_state


# From backend, run:
# python3 -m tests.api.admin.footer.00_get_footer

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.footer"


def main() -> None:
    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET FOOTER")
    res = session.get(f"{BASE}/api/admin/v1/footer", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    original_footer = assert_footer_data(body)

    write_footer_state({"original_footer": original_footer})

    print("AGENT CHECK: admin footer get uses ok/data/meta/error")
    print(f"AGENT CHECK: wrote original footer state to {STATE_PATH}")
    log("ADMIN FOOTER GET PASSED")


if __name__ == "__main__":
    main()
