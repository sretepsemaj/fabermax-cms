from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.site_settings.site_settings_contract import assert_site_settings_data
from tests.api.admin.site_settings.site_settings_state import STATE_PATH, write_site_settings_state


# From backend, run:
# python3 -m tests.api.admin.site_settings.00_get_site_settings

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.site"


def main() -> None:
    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET SITE SETTINGS")
    res = session.get(f"{BASE}/api/admin/v1/site", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    original_settings = assert_site_settings_data(body)

    write_site_settings_state({"original_settings": original_settings})

    print("AGENT CHECK: admin site settings get uses ok/data/meta/error")
    print(f"AGENT CHECK: wrote original site settings state to {STATE_PATH}")
    log("ADMIN SITE SETTINGS GET PASSED")


if __name__ == "__main__":
    main()
