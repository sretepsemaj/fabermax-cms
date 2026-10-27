from __future__ import annotations

from typing import Any

import requests

from tests.api._helpers import (
    assert_api_page_data,
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.cms_pages.cms_pages_state import STATE_PATH, write_cms_pages_state
from tests.api.admin.cms_pages.page_contract import assert_page_contract

# From backend, run:
# python3 -m tests.api.admin.cms_pages.00_post_create_pages

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.pages"
PUBLIC_PATH = "/agent-test-cms-public"
HIDDEN_PATH = "/agent-test-cms-hidden"


def page_payload(
    *,
    title: str,
    path: str,
    nav_order: int,
) -> dict[str, Any]:
    return {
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
            "schema": "page.sections.v1",
            "sections": [
                {
                    "id": "sec_flow_text",
                    "type": "rich_text",
                    "layout": "rich_text.default",
                    "content": {"heading": title, "body": f"{title} body"},
                }
            ],
        },
    }


def create_page(session: requests.Session, payload: dict[str, Any]) -> dict[str, Any]:
    res = session.post(f"{BASE}/api/admin/v1/pages", json=payload, timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(
        res,
        resource=ADMIN_RESOURCE,
        action="create",
        status_code=201,
    )
    page = assert_api_page_data(body)
    assert_page_contract(page)
    assert page["path"] == payload["path"]
    assert page["published"] is True
    return page


def main() -> None:
    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN POST CREATE PUBLIC CMS PAGE")
    public_page = create_page(
        session,
        page_payload(
            title="Agent Test CMS Public",
            path=PUBLIC_PATH,
            nav_order=901,
        ),
    )

    log("ADMIN POST CREATE SECOND CMS PAGE FOR PATCH/HIDDEN VISIBILITY")
    hidden_page = create_page(
        session,
        page_payload(
            title="Agent Test CMS Hidden",
            path=HIDDEN_PATH,
            nav_order=902,
        ),
    )

    state = {
        "public_page": {
            "id": public_page["id"],
            "path": public_page["path"],
        },
        "hidden_page": {
            "id": hidden_page["id"],
            "path": hidden_page["path"],
        },
    }
    write_cms_pages_state(state)

    print(f"AGENT CHECK: wrote CMS pages state to {STATE_PATH}")
    log("ADMIN CMS PAGES POST CREATE PASSED")


if __name__ == "__main__":
    main()
