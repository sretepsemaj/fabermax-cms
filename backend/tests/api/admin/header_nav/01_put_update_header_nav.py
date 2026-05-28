from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.header_nav.header_nav_contract import assert_header_nav_data
from tests.api.admin.header_nav.header_nav_state import (
    STATE_PATH,
    read_header_nav_state,
    write_header_nav_state,
)


# From backend, run:
# python3 -m tests.api.admin.header_nav.01_put_update_header_nav

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.header_nav"
TEST_UPDATE_PAYLOAD = {
    "layout_preset": "logo-site-inline-split",
    "sticky": False,
    "header_height": "compact",
    "background_color": "#f8fafc",
    "content_width": "site",
    "text_direction": "ltr",
    "show_site_name_with_logo": False,
    "brand_font_size": "md",
    "brand_font_weight": "semibold",
    "brand_letter_spacing": "normal",
    "brand_font_color": "#0f172a",
    "brand_gap": "normal",
    "brand_max_logo_height": "md",
    "nav_font_family": "system",
    "nav_font_size": "md",
    "nav_font_weight": "normal",
    "nav_text_transform": "none",
    "nav_letter_spacing": "normal",
    "link_spacing": "normal",
    "nav_font_color": "#1f2937",
    "nav_hover_color": "#2563eb",
    "show_bottom_border": True,
    "border_color": "#cbd5e1",
    "border_thickness": "medium",
}


def main() -> None:
    state = read_header_nav_state()
    assert state is not None, (
        "No header nav state found. Run this first:\n"
        "python3 -m tests.api.admin.header_nav.00_get_header_nav"
    )

    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN PUT UPDATE HEADER NAV")
    res = session.put(f"{BASE}/api/admin/v1/header-nav", json=TEST_UPDATE_PAYLOAD, timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
    updated_header_nav = assert_header_nav_data(body)

    for key, expected_value in TEST_UPDATE_PAYLOAD.items():
        assert updated_header_nav[key] == expected_value, f"Expected {key} to equal updated payload"

    state["expected_updated_header_nav"] = TEST_UPDATE_PAYLOAD
    write_header_nav_state(state)

    print("AGENT CHECK: admin header nav update returns updated singleton values")
    print(f"AGENT CHECK: wrote expected updated header nav to {STATE_PATH}")
    log("ADMIN HEADER NAV UPDATE PASSED")


if __name__ == "__main__":
    main()
