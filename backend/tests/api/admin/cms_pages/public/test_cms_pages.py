from __future__ import annotations

import time
from typing import Any

import os

import requests

from tests.api._helpers import (
    assert_api_error,
    assert_api_list_data,
    assert_api_page_data,
    assert_api_success,
    log,
    print_body,
)
from tests.api.admin.cms_pages.cms_pages_state import read_cms_pages_state


# From backend, run:
# python3 -m tests.api.public.test_cms_pages

BASE = os.getenv("BASE", "http://localhost:4000")
TIMEOUT = 10

PUBLIC_RESOURCE = "public.pages"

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

    for key in page:
        assert key == key.lower(), f"Page key should be snake_case/lowercase: {key}"

    assert isinstance(page["id"], int)
    assert isinstance(page["title"], str)
    assert isinstance(page["path"], str)
    assert isinstance(page["template"], str)
    assert isinstance(page["published"], bool)
    assert isinstance(page["show_in_nav"], bool)
    assert isinstance(page["content"], dict)
    assert page["path"].startswith("/")


def main() -> None:
    state = read_cms_pages_state()

    log("PUBLIC LIST RETURNS STABLE AGENT ENVELOPE")
    res = requests.get(f"{BASE}/api/public/v1/pages", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=PUBLIC_RESOURCE, action="list")
    items = assert_api_list_data(body)

    for item in items:
        assert_page_contract(item)
        assert item["published"] is True, "Public list should only expose published pages"

    print("AGENT CHECK: list response always uses ok/data/meta/error")
    print("AGENT CHECK: list payload always puts pages at data.items")
    print("AGENT CHECK: meta.count matches len(data.items)")

    if state is not None:
        public_path = state["public_page"]["path"]
        hidden_path = state["hidden_page"]["path"]

        paths = [item["path"] for item in items]
        assert public_path in paths, "Seeded published page should appear in public list"
        assert hidden_path not in paths, "Seeded unpublished page should not appear in public list"

        print("AGENT CHECK: seeded published page appears in public list")
        print("AGENT CHECK: seeded unpublished page is hidden from public list")

        path = public_path
    elif items:
        path = items[0]["path"]
    else:
        path = None

    if path is not None:

        log("PUBLIC BY PATH RETURNS PAGE WRAPPED IN DATA.PAGE")
        res = requests.get(
            f"{BASE}/api/public/v1/pages/by-path",
            params={"path": path},
            timeout=TIMEOUT,
        )
        print_body(res)

        body = assert_api_success(res, resource=PUBLIC_RESOURCE, action="get")
        page = assert_api_page_data(body)
        assert_page_contract(page)
        assert page["path"] == path
        assert page["published"] is True

        print("AGENT CHECK: get response always puts the page at data.page")
        print("AGENT CHECK: public by-path returns the same page contract as list items")
    else:
        print("AGENT CHECK: public list is empty, so by-path success check was skipped")

    if state is not None:
        hidden_path = state["hidden_page"]["path"]

        log("PUBLIC BY PATH HIDES SEEDED UNPUBLISHED PAGE")
        res = requests.get(
            f"{BASE}/api/public/v1/pages/by-path",
            params={"path": hidden_path},
            timeout=TIMEOUT,
        )
        print_body(res)

        assert_api_error(
            res,
            resource=PUBLIC_RESOURCE,
            action="get",
            code="PUBLIC_PAGE_NOT_FOUND",
            status_code=404,
        )

        print("AGENT CHECK: seeded unpublished page returns the standard public not-found envelope")

    log("PUBLIC BY PATH MISSING PAGE USES AGENT ERROR ENVELOPE")
    missing_path = f"/missing-agent-page-{int(time.time())}"
    res = requests.get(
        f"{BASE}/api/public/v1/pages/by-path",
        params={"path": missing_path},
        timeout=TIMEOUT,
    )
    print_body(res)

    assert_api_error(
        res,
        resource=PUBLIC_RESOURCE,
        action="get",
        code="PUBLIC_PAGE_NOT_FOUND",
        status_code=404,
    )

    print("AGENT CHECK: not-found response has ok=false, data=null, and error.code")
    print("AGENT CHECK: not-found response has no FastAPI detail wrapper")

    log("PUBLIC CMS PAGES AGENT CONTRACT PASSED")


if __name__ == "__main__":
    main()
