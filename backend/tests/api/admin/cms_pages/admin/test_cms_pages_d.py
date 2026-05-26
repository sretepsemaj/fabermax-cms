from __future__ import annotations

from typing import Any

import os

import requests

from tests.api._helpers import (
    assert_api_error,
    assert_api_success,
    log,
    print_body,
)
from tests.api.admin.cms_pages.cms_pages_state import clear_cms_pages_state, read_cms_pages_state


# From backend, run:
# python3 -m tests.api.admin.test_cms_pages_d

BASE = os.getenv("BASE", "http://localhost:4000")
TIMEOUT = 10
ADMIN_RESOURCE = "admin.pages"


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


def delete_page(session: requests.Session, page: dict[str, Any]) -> None:
    page_id = page["id"]

    log(f"ADMIN DELETE PAGE {page_id}")
    res = session.delete(f"{BASE}/api/admin/v1/pages/{page_id}", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="delete")
    data = body["data"]
    assert isinstance(data, dict), "delete data must be an object"
    assert data["deleted"] is True
    assert data["id"] == page_id

    print("AGENT CHECK: delete response uses data.deleted and data.id")

    log(f"ADMIN GET DELETED PAGE {page_id} RETURNS AGENT ERROR")
    res = session.get(f"{BASE}/api/admin/v1/pages/{page_id}", timeout=TIMEOUT)
    print_body(res)

    assert_api_error(
        res,
        resource=ADMIN_RESOURCE,
        action="get",
        code="ADMIN_PAGE_NOT_FOUND",
        status_code=404,
    )

    print("AGENT CHECK: deleted page returns ADMIN_PAGE_NOT_FOUND without detail wrapper")


def main() -> None:
    state = read_cms_pages_state()
    assert state is not None, (
        "No CMS pages state found. Run this first:\n"
        "python3 -m tests.api.admin.test_cms_pages_cru"
    )

    session = login()

    try:
        delete_page(session, state["public_page"])
        delete_page(session, state["hidden_page"])
    finally:
        clear_cms_pages_state()

    log("ADMIN CMS PAGES DELETE PASSED")


if __name__ == "__main__":
    main()
