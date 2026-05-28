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
    STATE_PATH,
    read_footer_state,
    write_footer_state,
)


# From backend, run:
# python3 -m tests.api.admin.footer.01_put_update_footer

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.footer"
TEST_UPDATE_PAYLOAD = {
    "enabled": True,
    "layout_preset": "columns",
    "content_width": "full",
    "background_color": "#0f172a",
    "text_color": "#f8fafc",
    "text_direction": "ltr",
    "show_logo": True,
    "show_site_name": False,
    "brand_layout": "inline",
    "logo_max_height": "lg",
    "show_page_links": False,
    "show_custom_links": True,
    "link_layout": "stacked",
    "show_tagline": True,
    "show_social_links": True,
    "show_copyright": True,
    "show_top_border": False,
    "border_color": "#38bdf8",
    "border_thickness": "thick",
    "content_json": {
        "tagline": "Agent footer contract update for public verification.",
        "custom_links": [
            {
                "id": "support",
                "label": "Support",
                "href": "/support",
                "target": "self",
            },
            {
                "id": "press-kit",
                "label": "Press Kit",
                "href": "https://example.com/press-kit",
                "target": "blank",
            },
        ],
        "social_links": [
            {
                "id": "github",
                "platform": "github",
                "label": "GitHub",
                "href": "https://github.com/example",
            },
            {
                "id": "youtube",
                "platform": "youtube",
                "label": "YouTube",
                "href": "https://youtube.com/@example",
            },
        ],
        "copyright": {
            "mode": "custom",
            "text": "© Agent Footer Contract Test",
        },
    },
}


def main() -> None:
    state = read_footer_state()
    assert state is not None, (
        "No footer state found. Run this first:\n"
        "python3 -m tests.api.admin.footer.00_get_footer"
    )

    original_footer = state["original_footer"]
    changed_keys = [
        key for key, value in TEST_UPDATE_PAYLOAD.items() if original_footer[key] != value
    ]
    assert changed_keys, "Test update payload must differ from the original footer settings"

    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN PUT UPDATE FOOTER")
    res = session.put(f"{BASE}/api/admin/v1/footer", json=TEST_UPDATE_PAYLOAD, timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
    updated_footer = assert_footer_data(body)

    for key, expected_value in TEST_UPDATE_PAYLOAD.items():
        assert updated_footer[key] == expected_value, f"Expected {key} to equal updated payload"

    state["expected_updated_footer"] = TEST_UPDATE_PAYLOAD
    write_footer_state(state)

    print(f"AGENT CHECK: footer update changed keys: {', '.join(changed_keys)}")
    print("AGENT CHECK: admin footer update returns updated singleton values")
    print(f"AGENT CHECK: wrote expected updated footer to {STATE_PATH}")
    log("ADMIN FOOTER UPDATE PASSED")


if __name__ == "__main__":
    main()
