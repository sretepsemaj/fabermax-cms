from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.site_config.site_config_contract import (
    assert_site_config_data,
    assert_site_config_matches_payload,
)
from tests.api.admin.site_config.site_config_state import (
    STATE_PATH,
    read_site_config_state,
    write_site_config_state,
)


# From backend, run:
# python3 -m tests.api.admin.site_config.01_post_update_site_config

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.site_config"
TEST_UPDATE_PAYLOAD = {
    "identity": {
        "site_name": "Agent Test Site Config",
        "logo_path": None,
        "logo_alt_text": "Agent Test Site Config",
    },
    "brand": {
        "site_name_font": "system-ui",
    },
    "theme": {
        "preset_key": "agent-test",
        "fonts": {
            "primary": "system-ui",
            "brand": "system-ui",
            "nav": "system-ui",
        },
        "colors": {
            "page": {
                "bg": "#f8fafc",
                "panel": "#ffffff",
                "text": "#0f172a",
                "text_muted": "#475569",
                "border": "#cbd5e1",
            },
            "header": {
                "bg": "#ffffff",
                "text": "#0f172a",
                "border": "#e2e8f0",
            },
            "footer": {
                "bg": "#e2e8f0",
                "text": "#0f172a",
                "border": "#cbd5e1",
            },
            "button": {
                "bg": "#111827",
                "bg_hover": "#1f2937",
                "text": "#ffffff",
                "text_hover": "#f9fafb",
            },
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
    "seo_defaults": {
        "title": "Agent Test Site Config SEO",
        "description": "Agent test site config update contract.",
    },
}


def main() -> None:
    state = read_site_config_state()
    assert state is not None, (
        "No site config state found. Run this first:\n"
        "python3 -m tests.api.admin.site_config.00_get_site_config"
    )

    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN PUT UPDATE SITE CONFIG")
    res = session.put(f"{BASE}/api/admin/v2/site-config", json=TEST_UPDATE_PAYLOAD, timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
    updated_config = assert_site_config_data(body)
    assert_site_config_matches_payload(updated_config, TEST_UPDATE_PAYLOAD)

    state["expected_updated_config"] = TEST_UPDATE_PAYLOAD
    write_site_config_state(state)

    print("AGENT CHECK: admin site config update returns updated singleton values")
    print(f"AGENT CHECK: wrote expected updated site config to {STATE_PATH}")
    log("ADMIN SITE CONFIG UPDATE PASSED")


if __name__ == "__main__":
    main()
