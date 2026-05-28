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
    clear_header_nav_state,
    read_header_nav_state,
)


# From backend, run:
# python3 -m tests.api.admin.header_nav.03_restore_header_nav

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.header_nav"


def main() -> None:
    state = read_header_nav_state()
    assert state is not None, (
        "No header nav state found. Run this first:\n"
        "python3 -m tests.api.admin.header_nav.00_get_header_nav"
    )
    assert "original_header_nav" in state, "Header nav state is missing original_header_nav"

    session = login_admin(base=BASE, timeout=TIMEOUT)
    original_header_nav = state["original_header_nav"]
    restore_payload = {
        "layout_preset": original_header_nav["layout_preset"],
        "sticky": original_header_nav["sticky"],
        "header_height": original_header_nav["header_height"],
        "background_color": original_header_nav["background_color"],
        "content_width": original_header_nav["content_width"],
        "text_direction": original_header_nav["text_direction"],
        "show_site_name_with_logo": original_header_nav["show_site_name_with_logo"],
        "brand_font_size": original_header_nav["brand_font_size"],
        "brand_font_weight": original_header_nav["brand_font_weight"],
        "brand_letter_spacing": original_header_nav["brand_letter_spacing"],
        "brand_font_color": original_header_nav["brand_font_color"],
        "brand_gap": original_header_nav["brand_gap"],
        "brand_max_logo_height": original_header_nav["brand_max_logo_height"],
        "nav_font_family": original_header_nav["nav_font_family"],
        "nav_font_size": original_header_nav["nav_font_size"],
        "nav_font_weight": original_header_nav["nav_font_weight"],
        "nav_text_transform": original_header_nav["nav_text_transform"],
        "nav_letter_spacing": original_header_nav["nav_letter_spacing"],
        "link_spacing": original_header_nav["link_spacing"],
        "nav_font_color": original_header_nav["nav_font_color"],
        "nav_hover_color": original_header_nav["nav_hover_color"],
        "show_bottom_border": original_header_nav["show_bottom_border"],
        "border_color": original_header_nav["border_color"],
        "border_thickness": original_header_nav["border_thickness"],
    }

    try:
        log("ADMIN RESTORE ORIGINAL HEADER NAV")
        res = session.put(f"{BASE}/api/admin/v1/header-nav", json=restore_payload, timeout=TIMEOUT)
        print_body(res)

        body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
        restored_header_nav = assert_header_nav_data(body)

        for key, expected_value in restore_payload.items():
            assert restored_header_nav[key] == expected_value, f"Expected restored {key} to match original header nav"

        print("AGENT CHECK: admin restore reapplies original singleton header nav")
    finally:
        clear_header_nav_state()

    log("ADMIN HEADER NAV RESTORE PASSED")


if __name__ == "__main__":
    main()
