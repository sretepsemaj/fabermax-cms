from __future__ import annotations

from typing import Any

import os

import requests

from tests.api._helpers import assert_api_success, log, print_body


# From backend, run:
# python3 -m tests.api.admin.footer.footer_flow

BASE = os.getenv("BASE", "http://localhost:4000")
TIMEOUT = 10

ADMIN_RESOURCE = "admin.footer"
PUBLIC_RESOURCE = "public.footer"

EXPECTED_FOOTER_KEYS = {
    "id",
    "enabled",
    "layout_preset",
    "content_width",
    "background_color",
    "text_color",
    "text_direction",
    "show_logo",
    "show_site_name",
    "brand_layout",
    "logo_max_height",
    "show_page_links",
    "show_custom_links",
    "link_layout",
    "show_tagline",
    "show_social_links",
    "show_copyright",
    "show_top_border",
    "border_color",
    "border_thickness",
    "content_json",
    "updated_at",
}

EXPECTED_CONTENT_KEYS = {
    "tagline",
    "custom_links",
    "social_links",
    "copyright",
}

EXPECTED_CUSTOM_LINK_KEYS = {
    "id",
    "label",
    "href",
    "target",
}

EXPECTED_SOCIAL_LINK_KEYS = {
    "id",
    "platform",
    "label",
    "href",
}

EXPECTED_COPYRIGHT_KEYS = {
    "mode",
    "text",
}


def assert_footer_contract(footer: dict[str, Any]) -> None:
    missing = EXPECTED_FOOTER_KEYS - set(footer.keys())
    assert not missing, f"Missing footer keys: {missing}"

    assert isinstance(footer["id"], int)
    assert isinstance(footer["enabled"], bool)
    assert isinstance(footer["layout_preset"], str)
    assert isinstance(footer["content_width"], str)
    assert footer["background_color"] is None or isinstance(footer["background_color"], str)
    assert footer["text_color"] is None or isinstance(footer["text_color"], str)
    assert isinstance(footer["text_direction"], str)
    assert isinstance(footer["show_logo"], bool)
    assert isinstance(footer["show_site_name"], bool)
    assert isinstance(footer["brand_layout"], str)
    assert isinstance(footer["logo_max_height"], str)
    assert isinstance(footer["show_page_links"], bool)
    assert isinstance(footer["show_custom_links"], bool)
    assert isinstance(footer["link_layout"], str)
    assert isinstance(footer["show_tagline"], bool)
    assert isinstance(footer["show_social_links"], bool)
    assert isinstance(footer["show_copyright"], bool)
    assert isinstance(footer["show_top_border"], bool)
    assert footer["border_color"] is None or isinstance(footer["border_color"], str)
    assert isinstance(footer["border_thickness"], str)
    assert isinstance(footer["updated_at"], str)

    assert_footer_content_contract(footer["content_json"])


def assert_footer_content_contract(content: Any) -> None:
    assert isinstance(content, dict), "footer content_json must be an object"

    missing = EXPECTED_CONTENT_KEYS - set(content.keys())
    assert not missing, f"Missing footer content_json keys: {missing}"

    assert isinstance(content["tagline"], str)
    assert isinstance(content["custom_links"], list)
    assert isinstance(content["social_links"], list)
    assert isinstance(content["copyright"], dict)

    for custom_link in content["custom_links"]:
        assert isinstance(custom_link, dict), "custom link must be an object"
        missing_link_keys = EXPECTED_CUSTOM_LINK_KEYS - set(custom_link.keys())
        assert not missing_link_keys, f"Missing custom link keys: {missing_link_keys}"
        assert isinstance(custom_link["id"], str)
        assert isinstance(custom_link["label"], str)
        assert isinstance(custom_link["href"], str)
        assert isinstance(custom_link["target"], str)

    for social_link in content["social_links"]:
        assert isinstance(social_link, dict), "social link must be an object"
        missing_social_keys = EXPECTED_SOCIAL_LINK_KEYS - set(social_link.keys())
        assert not missing_social_keys, f"Missing social link keys: {missing_social_keys}"
        assert isinstance(social_link["id"], str)
        assert isinstance(social_link["platform"], str)
        assert isinstance(social_link["label"], str)
        assert isinstance(social_link["href"], str)

    copyright = content["copyright"]
    missing_copyright_keys = EXPECTED_COPYRIGHT_KEYS - set(copyright.keys())
    assert not missing_copyright_keys, f"Missing copyright keys: {missing_copyright_keys}"
    assert isinstance(copyright["mode"], str)
    assert isinstance(copyright["text"], str)


def assert_footer_data(body: dict[str, Any]) -> dict[str, Any]:
    footer = body["data"]
    assert isinstance(footer, dict), "footer response data must be an object"
    assert_footer_contract(footer)
    return footer


def login() -> requests.Session:
    session = requests.Session()

    log("ADMIN LOGIN")
    res = session.post(
        f"{BASE}/api/admin/v1/auth/login",
        json={"username": "admin", "password": "password"},
        timeout=TIMEOUT,
    )
    print_body(res)
    assert res.status_code == 200, f"Login failed: {res.status_code} -> {res.text}"

    return session


def build_update_payload(current: dict[str, Any]) -> dict[str, Any]:
    return {
        "enabled": True,
        "layout_preset": "columns",
        "content_width": "wide",
        "background_color": "#ffffff",
        "text_color": "#111111",
        "text_direction": "ltr",
        "show_logo": not current["show_logo"],
        "show_site_name": True,
        "brand_layout": "inline",
        "logo_max_height": "md",
        "show_page_links": True,
        "show_custom_links": True,
        "link_layout": "columns",
        "show_tagline": True,
        "show_social_links": True,
        "show_copyright": True,
        "show_top_border": True,
        "border_color": "#dddddd",
        "border_thickness": "medium",
        "content_json": {
            "tagline": "Agent edited footer tagline.",
            "custom_links": [
                {
                    "id": "newsletter",
                    "label": "Newsletter",
                    "href": "/newsletter",
                    "target": "self",
                }
            ],
            "social_links": [
                {
                    "id": "instagram",
                    "platform": "instagram",
                    "label": "Instagram",
                    "href": "https://instagram.com/example",
                }
            ],
            "copyright": {
                "mode": "generated",
                "text": "© {year} {site_name}",
            },
        },
    }


def main() -> None:
    session = login()

    log("ADMIN GET FOOTER RETURNS AGENT ENVELOPE")
    res = session.get(f"{BASE}/api/admin/v1/footer", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    current_footer = assert_footer_data(body)

    print("AGENT CHECK: admin footer get uses ok/data/meta/error")

    update_payload = build_update_payload(current_footer)

    log("ADMIN PUT FOOTER RETURNS AGENT ENVELOPE")
    res = session.put(
        f"{BASE}/api/admin/v1/footer",
        json=update_payload,
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
    updated_footer = assert_footer_data(body)

    for key, value in update_payload.items():
        assert updated_footer[key] == value, f"{key} did not update"

    print("AGENT CHECK: admin footer update returns full updated shape")

    log("PUBLIC GET FOOTER RETURNS SAME AGENT ENVELOPE")
    res = requests.get(f"{BASE}/api/public/v1/footer", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=PUBLIC_RESOURCE, action="get")
    public_footer = assert_footer_data(body)

    for key, value in update_payload.items():
        assert public_footer[key] == value, f"public {key} did not match admin update"

    print("AGENT CHECK: public footer sees the admin-updated settings")
    log("FOOTER AGENT CONTRACT FLOW PASSED")


if __name__ == "__main__":
    main()
