from __future__ import annotations

from tests.api._helpers import (
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.footer.footer_contract import assert_footer_data
from tests.api.admin.footer.footer_state import (
    clear_footer_state,
    read_footer_state,
)


# From backend, run:
# python3 -m tests.api.admin.footer.03_restore_footer

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.footer"


def main() -> None:
    state = read_footer_state()
    assert state is not None, (
        "No footer state found. Run this first:\n"
        "python3 -m tests.api.admin.footer.00_get_footer"
    )
    assert "original_footer" in state, "Footer state is missing original_footer"

    session = login_admin(base=BASE, timeout=TIMEOUT)
    original_footer = state["original_footer"]
    restore_payload = {
        "enabled": original_footer["enabled"],
        "layout_preset": original_footer["layout_preset"],
        "content_width": original_footer["content_width"],
        "background_color": original_footer["background_color"],
        "text_color": original_footer["text_color"],
        "text_direction": original_footer["text_direction"],
        "show_logo": original_footer["show_logo"],
        "show_site_name": original_footer["show_site_name"],
        "brand_layout": original_footer["brand_layout"],
        "logo_max_height": original_footer["logo_max_height"],
        "show_page_links": original_footer["show_page_links"],
        "show_custom_links": original_footer["show_custom_links"],
        "link_layout": original_footer["link_layout"],
        "show_tagline": original_footer["show_tagline"],
        "show_social_links": original_footer["show_social_links"],
        "show_copyright": original_footer["show_copyright"],
        "show_top_border": original_footer["show_top_border"],
        "border_color": original_footer["border_color"],
        "border_thickness": original_footer["border_thickness"],
        "content_json": original_footer["content_json"],
    }

    try:
        log("ADMIN RESTORE ORIGINAL FOOTER")
        res = session.put(f"{BASE}/api/admin/v1/footer", json=restore_payload, timeout=TIMEOUT)
        print_body(res)

        body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
        restored_footer = assert_footer_data(body)

        for key, expected_value in restore_payload.items():
            assert restored_footer[key] == expected_value, f"Expected restored {key} to match original footer"

        print("AGENT CHECK: admin restore reapplies original singleton footer")
    finally:
        clear_footer_state()

    log("ADMIN FOOTER RESTORE PASSED")


if __name__ == "__main__":
    main()
