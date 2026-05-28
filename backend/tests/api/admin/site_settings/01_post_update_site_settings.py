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
    STATE_PATH,
    read_site_settings_state,
    write_site_settings_state,
)


# From backend, run:
# python3 -m tests.api.admin.site_settings.01_post_update_site_settings

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.site"
TEST_UPDATE_PAYLOAD = {
    "site_name": "Agent Test Site Settings",
    "site_name_font": "system-ui",
    "logo_path": None,
    "primary_font": "system-ui",
    "theme": {
        "colors": {
            "bg": "#f8fafc",
            "panel": "#ffffff",
            "text": "#0f172a",
            "text_muted": "#475569",
            "border": "#cbd5e1",
            "border_soft": "#e2e8f0",
            "button_bg": "#111827",
            "button_bg_hover": "#1f2937",
            "button_text": "#ffffff",
            "button_text_hover": "#f9fafb",
        },
        "layout": {
            "container_width": "1120px",
            "content_width": "720px",
        },
        "radius": {
            "card": "10px",
            "button": "8px",
            "input": "6px",
        },
    },
    "default_seo_title": "Agent Test Site Settings SEO",
    "default_seo_description": "Agent test site settings update contract.",
}


def main() -> None:
    state = read_site_settings_state()
    assert state is not None, (
        "No site settings state found. Run this first:\n"
        "python3 -m tests.api.admin.site_settings.00_get_site_settings"
    )

    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN POST UPDATE SITE SETTINGS")
    res = session.post(f"{BASE}/api/admin/v1/site", json=TEST_UPDATE_PAYLOAD, timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
    updated_settings = assert_site_settings_data(body)

    for key, expected_value in TEST_UPDATE_PAYLOAD.items():
        assert updated_settings[key] == expected_value, f"Expected {key} to equal updated payload"

    state["expected_updated_settings"] = TEST_UPDATE_PAYLOAD
    write_site_settings_state(state)

    print("AGENT CHECK: admin site settings update returns updated singleton values")
    print(f"AGENT CHECK: wrote expected updated site settings to {STATE_PATH}")
    log("ADMIN SITE SETTINGS UPDATE PASSED")


if __name__ == "__main__":
    main()
