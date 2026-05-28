from __future__ import annotations

import time
from typing import Any

import os

import requests

from tests.api._helpers import assert_api_success, log, print_body


# From backend, run:
# python3 -m tests.api.admin.site_settings.site_settings_flow

BASE = os.getenv("BASE", "http://localhost:4000")
TIMEOUT = 10

ADMIN_RESOURCE = "admin.site"
PUBLIC_RESOURCE = "public.site"


EXPECTED_SITE_KEYS = {
    "id",
    "site_name",
    "site_name_font",
    "logo_path",
    "primary_font",
    "theme",
    "default_seo_title",
    "default_seo_description",
    "updated_at",
}


def assert_site_contract(site: dict[str, Any]) -> None:
    missing = EXPECTED_SITE_KEYS - set(site.keys())
    assert not missing, f"Missing site keys: {missing}"

    assert isinstance(site["id"], int)
    assert isinstance(site["site_name"], str)
    assert site["site_name_font"] is None or isinstance(site["site_name_font"], str)
    assert site["logo_path"] is None or isinstance(site["logo_path"], str)
    assert site["primary_font"] is None or isinstance(site["primary_font"], str)
    assert site["theme"] is None or isinstance(site["theme"], dict)
    assert site["default_seo_title"] is None or isinstance(site["default_seo_title"], str)
    assert site["default_seo_description"] is None or isinstance(site["default_seo_description"], str)
    assert isinstance(site["updated_at"], str)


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


def assert_site_data(body: dict[str, Any]) -> dict[str, Any]:
    site = body["data"]
    assert isinstance(site, dict), "site response data must be an object"
    assert_site_contract(site)
    return site


def main() -> None:
    session = login()
    stamp = int(time.time())

    log("ADMIN GET SITE RETURNS AGENT ENVELOPE")
    res = session.get(f"{BASE}/api/admin/v1/site", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    original_site = assert_site_data(body)

    print("AGENT CHECK: admin site get uses ok/data/meta/error")

    update_payload = {
        "site_name": f"Agent Site {stamp}",
        "site_name_font": "system",
        "logo_path": original_site["logo_path"],
        "primary_font": "system",
        "theme": {
            "colors": {
                "bg": "#ffffff",
                "text": "#111111",
                "button_bg": "#111111",
                "button_text": "#ffffff",
            },
            "layout": {
                "container_width": "1120px",
                "content_width": "720px",
            },
            "radius": {
                "card": "8px",
                "button": "6px",
            },
        },
        "default_seo_title": f"Agent Site SEO {stamp}",
        "default_seo_description": "Agent site settings contract test.",
    }

    log("ADMIN UPDATE SITE RETURNS AGENT ENVELOPE")
    res = session.post(f"{BASE}/api/admin/v1/site", json=update_payload, timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
    updated_site = assert_site_data(body)

    assert updated_site["site_name"] == update_payload["site_name"]
    assert updated_site["primary_font"] == update_payload["primary_font"]
    assert updated_site["default_seo_title"] == update_payload["default_seo_title"]
    assert updated_site["default_seo_description"] == update_payload["default_seo_description"]

    print("AGENT CHECK: admin site update returns updated site data")

    log("PUBLIC GET SITE RETURNS SAME AGENT ENVELOPE")
    res = requests.get(f"{BASE}/api/public/v1/site", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=PUBLIC_RESOURCE, action="get")
    public_site = assert_site_data(body)

    assert public_site["site_name"] == updated_site["site_name"]
    assert public_site["default_seo_title"] == updated_site["default_seo_title"]
    assert public_site["default_seo_description"] == updated_site["default_seo_description"]

    print("AGENT CHECK: public site get sees the admin-updated site settings")
    log("SITE SETTINGS AGENT CONTRACT FLOW PASSED")


if __name__ == "__main__":
    main()

