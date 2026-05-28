from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.site_settings.site_settings_contract import assert_site_settings_data
from tests.api.admin.site_settings.site_settings_state import (
    clear_site_settings_state,
    read_site_settings_state,
)


# From backend, run:
# python3 -m tests.api.admin.site_settings.03_restore_site_settings

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.site"


def main() -> None:
    state = read_site_settings_state()
    assert state is not None, (
        "No site settings state found. Run this first:\n"
        "python3 -m tests.api.admin.site_settings.00_get_site_settings"
    )
    assert "original_settings" in state, "Site settings state is missing original_settings"

    session = login_admin(base=BASE, timeout=TIMEOUT)
    original_settings = state["original_settings"]
    restore_payload = {
        "site_name": original_settings["site_name"],
        "site_name_font": original_settings["site_name_font"],
        "logo_path": original_settings["logo_path"],
        "primary_font": original_settings["primary_font"],
        "theme": original_settings["theme"],
        "default_seo_title": original_settings["default_seo_title"],
        "default_seo_description": original_settings["default_seo_description"],
    }

    try:
        log("ADMIN RESTORE ORIGINAL SITE SETTINGS")
        res = session.post(f"{BASE}/api/admin/v1/site", json=restore_payload, timeout=TIMEOUT)
        print_body(res)

        body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
        restored_settings = assert_site_settings_data(body)

        for key, expected_value in restore_payload.items():
            assert restored_settings[key] == expected_value, f"Expected restored {key} to match original settings"

        print("AGENT CHECK: admin restore reapplies original singleton site settings")
    finally:
        clear_site_settings_state()

    log("ADMIN SITE SETTINGS RESTORE PASSED")


if __name__ == "__main__":
    main()
