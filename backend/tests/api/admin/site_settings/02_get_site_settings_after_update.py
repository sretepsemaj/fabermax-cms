from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.site_settings.site_settings_contract import assert_site_settings_data
from tests.api.admin.site_settings.site_settings_state import read_site_settings_state


# From backend, run:
# python3 -m tests.api.admin.site_settings.02_get_site_settings_after_update

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.site"


def main() -> None:
    state = read_site_settings_state()
    assert state is not None, (
        "No site settings state found. Run this first:\n"
        "python3 -m tests.api.admin.site_settings.00_get_site_settings"
    )
    assert "expected_updated_settings" in state, (
        "No expected updated site settings found. Run this first:\n"
        "python3 -m tests.api.admin.site_settings.01_post_update_site_settings"
    )

    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET SITE SETTINGS AFTER UPDATE")
    res = session.get(f"{BASE}/api/admin/v1/site", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    site_settings = assert_site_settings_data(body)

    for key, expected_value in state["expected_updated_settings"].items():
        assert site_settings[key] == expected_value, f"Expected {key} to match updated site settings"

    print("AGENT CHECK: admin get reflects updated site settings values")
    log("ADMIN SITE SETTINGS GET AFTER UPDATE PASSED")


if __name__ == "__main__":
    main()
