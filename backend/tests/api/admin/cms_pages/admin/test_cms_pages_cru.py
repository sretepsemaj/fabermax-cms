from __future__ import annotations

import time
from typing import Any

import os

import requests

from tests.api._helpers import (
    assert_api_list_data,
    assert_api_page_data,
    assert_api_success,
    log,
    print_body,
)
from tests.api.admin.cms_pages.cms_pages_state import STATE_PATH, write_cms_pages_state


# From backend, run:
# python3 -m tests.api.admin.test_cms_pages_cru

BASE = os.getenv("BASE", "http://localhost:4000")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin")
TIMEOUT = 10
ADMIN_RESOURCE = "admin.pages"

EXPECTED_PAGE_KEYS = {
    "id",
    "title",
    "path",
    "template",
    "published",
    "show_in_nav",
    "nav_label",
    "nav_order",
    "seo_title",
    "seo_description",
    "content",
    "created_at",
    "updated_at",
}


def assert_page_contract(page: dict[str, Any]) -> None:
    missing = EXPECTED_PAGE_KEYS - set(page.keys())
    assert not missing, f"Missing page keys: {missing}"

    assert isinstance(page["id"], int)
    assert isinstance(page["title"], str)
    assert isinstance(page["path"], str)
    assert isinstance(page["template"], str)
    assert isinstance(page["published"], bool)
    assert isinstance(page["show_in_nav"], bool)
    assert isinstance(page["content"], dict)
    assert page["path"].startswith("/")


def login() -> requests.Session:
    session = requests.Session()

    log("ADMIN LOGIN")
    res = session.post(
        f"{BASE}/api/admin/v1/auth/login",
        json={"username": ADMIN_USERNAME, "password": ADMIN_PASSWORD},
        timeout=TIMEOUT,
    )
    print_body(res)
    assert res.status_code == 200, f"Login failed: {res.status_code} -> {res.text}"

    return session


def create_page(
    session: requests.Session,
    *,
    title: str,
    path: str,
    nav_order: int,
) -> dict[str, Any]:
    res = session.post(
        f"{BASE}/api/admin/v1/pages",
        json={
            "title": title,
            "path": path,
            "template": "content",
            "published": True,
            "show_in_nav": True,
            "nav_label": title,
            "nav_order": nav_order,
            "seo_title": f"{title} SEO",
            "seo_description": f"{title} SEO description",
            "content": {
                "sections": [
                    {
                        "layout": "centered",
                        "heading": title,
                        "body": f"{title} body",
                    }
                ]
            },
        },
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(
        res,
        resource=ADMIN_RESOURCE,
        action="create",
        status_code=201,
    )
    page = assert_api_page_data(body)
    assert_page_contract(page)
    assert page["published"] is True

    return page


def get_page(session: requests.Session, page_id: int) -> dict[str, Any]:
    res = session.get(f"{BASE}/api/admin/v1/pages/{page_id}", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    page = assert_api_page_data(body)
    assert_page_contract(page)

    return page


def main() -> None:
    session = login()
    stamp = int(time.time())

    public_path = f"/agent-cru-public-{stamp}"
    hidden_path = f"/agent-cru-hidden-{stamp}"

    log("ADMIN CREATE PUBLISHED PAGE A")
    public_page = create_page(
        session,
        title=f"Agent CRU Public {stamp}",
        path=public_path,
        nav_order=901,
    )

    log("ADMIN CREATE PUBLISHED PAGE B")
    hidden_page = create_page(
        session,
        title=f"Agent CRU Hidden {stamp}",
        path=hidden_path,
        nav_order=902,
    )

    log("ADMIN LIST SHOWS BOTH CREATED PAGES")
    res = session.get(f"{BASE}/api/admin/v1/pages", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="list")
    items = assert_api_list_data(body)
    paths = [item["path"] for item in items]

    assert public_path in paths, "Admin list should include page A"
    assert hidden_path in paths, "Admin list should include page B before update"

    print("AGENT CHECK: admin list uses data.items and meta.count")

    log("ADMIN GET PAGE A BY ID")
    fetched_public_page = get_page(session, public_page["id"])
    assert fetched_public_page["path"] == public_path

    log("ADMIN GET PAGE B BY ID")
    fetched_hidden_page = get_page(session, hidden_page["id"])
    assert fetched_hidden_page["path"] == hidden_path

    log("ADMIN UPDATE PAGE B TO UNPUBLISHED")
    res = session.patch(
        f"{BASE}/api/admin/v1/pages/{hidden_page['id']}",
        json={
            "published": False,
            "show_in_nav": False,
            "nav_label": None,
            "title": f"Agent CRU Hidden Updated {stamp}",
        },
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
    updated_hidden_page = assert_api_page_data(body)
    assert_page_contract(updated_hidden_page)
    assert updated_hidden_page["id"] == hidden_page["id"]
    assert updated_hidden_page["path"] == hidden_path
    assert updated_hidden_page["published"] is False
    assert updated_hidden_page["show_in_nav"] is False

    state = {
        "created_at": stamp,
        "public_page": {
            "id": public_page["id"],
            "path": public_path,
        },
        "hidden_page": {
            "id": hidden_page["id"],
            "path": hidden_path,
        },
    }
    write_cms_pages_state(state)

    print(f"AGENT CHECK: wrote shared CMS pages state to {STATE_PATH}")
    log("ADMIN CMS PAGES CREATE READ UPDATE PASSED")


if __name__ == "__main__":
    main()
