from __future__ import annotations

from typing import Any

import os

import requests

from tests.api._helpers import assert_api_success, log, print_body


# From backend, run:
# python3 -m tests.api.admin.header_nav.header_nav_flow

BASE = os.getenv("BASE", "http://localhost:4000")
TIMEOUT = 10

ADMIN_RESOURCE = "admin.header_nav"
PUBLIC_RESOURCE = "public.header_nav"

EXPECTED_HEADER_NAV_KEYS = {
    "id",
    "layout_preset",
    "sticky",
    "header_height",
    "background_color",
    "content_width",
    "text_direction",
    "show_site_name_with_logo",
    "brand_font_size",
    "brand_font_weight",
    "brand_letter_spacing",
    "brand_font_color",
    "brand_gap",
    "brand_max_logo_height",
    "nav_font_family",
    "nav_font_size",
    "nav_font_weight",
    "nav_text_transform",
    "nav_letter_spacing",
    "link_spacing",
    "nav_font_color",
    "nav_hover_color",
    "show_bottom_border",
    "border_color",
    "border_thickness",
    "updated_at",
}


def assert_header_nav_contract(header_nav: dict[str, Any]) -> None:
    missing = EXPECTED_HEADER_NAV_KEYS - set(header_nav.keys())
    assert not missing, f"Missing header nav keys: {missing}"

    assert isinstance(header_nav["id"], int)
    assert isinstance(header_nav["layout_preset"], str)
    assert isinstance(header_nav["sticky"], bool)
    assert isinstance(header_nav["header_height"], str)
    assert header_nav["background_color"] is None or isinstance(header_nav["background_color"], str)
    assert isinstance(header_nav["content_width"], str)
    assert isinstance(header_nav["text_direction"], str)
    assert isinstance(header_nav["show_site_name_with_logo"], bool)
    assert isinstance(header_nav["brand_font_size"], str)
    assert isinstance(header_nav["brand_font_weight"], str)
    assert isinstance(header_nav["brand_letter_spacing"], str)
    assert header_nav["brand_font_color"] is None or isinstance(header_nav["brand_font_color"], str)
    assert isinstance(header_nav["brand_gap"], str)
    assert isinstance(header_nav["brand_max_logo_height"], str)
    assert header_nav["nav_font_family"] is None or isinstance(header_nav["nav_font_family"], str)
    assert isinstance(header_nav["nav_font_size"], str)
    assert isinstance(header_nav["nav_font_weight"], str)
    assert isinstance(header_nav["nav_text_transform"], str)
    assert isinstance(header_nav["nav_letter_spacing"], str)
    assert isinstance(header_nav["link_spacing"], str)
    assert header_nav["nav_font_color"] is None or isinstance(header_nav["nav_font_color"], str)
    assert header_nav["nav_hover_color"] is None or isinstance(header_nav["nav_hover_color"], str)
    assert isinstance(header_nav["show_bottom_border"], bool)
    assert header_nav["border_color"] is None or isinstance(header_nav["border_color"], str)
    assert isinstance(header_nav["border_thickness"], str)
    assert isinstance(header_nav["updated_at"], str)


def assert_header_nav_data(body: dict[str, Any]) -> dict[str, Any]:
    header_nav = body["data"]
    assert isinstance(header_nav, dict), "header nav response data must be an object"
    assert_header_nav_contract(header_nav)
    return header_nav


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
        "layout_preset": "stacked-centered",
        "sticky": not current["sticky"],
        "header_height": "tall",
        "background_color": "#ffffff",
        "content_width": "wide",
        "text_direction": "ltr",
        "show_site_name_with_logo": True,
        "brand_font_size": "lg",
        "brand_font_weight": "bold",
        "brand_letter_spacing": "wide",
        "brand_font_color": "#111111",
        "brand_gap": "wide",
        "brand_max_logo_height": "lg",
        "nav_font_family": "system",
        "nav_font_size": "md",
        "nav_font_weight": "semibold",
        "nav_text_transform": "uppercase",
        "nav_letter_spacing": "wide",
        "link_spacing": "wide",
        "nav_font_color": "#222222",
        "nav_hover_color": "#555555",
        "show_bottom_border": True,
        "border_color": "#dddddd",
        "border_thickness": "thin",
    }


def main() -> None:
    session = login()

    log("ADMIN GET HEADER NAV RETURNS AGENT ENVELOPE")
    res = session.get(f"{BASE}/api/admin/v1/header-nav", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    current_header_nav = assert_header_nav_data(body)

    print("AGENT CHECK: admin header nav get uses ok/data/meta/error")

    update_payload = build_update_payload(current_header_nav)

    log("ADMIN PUT HEADER NAV RETURNS AGENT ENVELOPE")
    res = session.put(
        f"{BASE}/api/admin/v1/header-nav",
        json=update_payload,
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
    updated_header_nav = assert_header_nav_data(body)

    for key, value in update_payload.items():
        assert updated_header_nav[key] == value, f"{key} did not update"

    print("AGENT CHECK: admin header nav update returns full updated shape")

    log("PUBLIC GET HEADER NAV RETURNS SAME AGENT ENVELOPE")
    res = requests.get(f"{BASE}/api/public/v1/navigation/header/header-nav", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=PUBLIC_RESOURCE, action="get")
    public_header_nav = assert_header_nav_data(body)

    for key, value in update_payload.items():
        assert public_header_nav[key] == value, f"public {key} did not match admin update"

    print("AGENT CHECK: public header nav sees the admin-updated settings")
    log("HEADER NAV AGENT CONTRACT FLOW PASSED")


if __name__ == "__main__":
    main()

