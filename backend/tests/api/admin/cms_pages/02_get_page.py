from __future__ import annotations

import requests

from tests.api._helpers import (
    assert_api_page_data,
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.cms_pages.cms_pages_state import read_cms_pages_state
from tests.api.admin.cms_pages.page_contract import assert_page_contract


# From backend, run:
# python3 -m tests.api.admin.cms_pages.02_get_page

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.pages"


def get_page(session: requests.Session, page: dict[str, object]) -> dict[str, object]:
    page_id = page["id"]
    res = session.get(f"{BASE}/api/admin/v1/pages/{page_id}", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="get")
    fetched_page = assert_api_page_data(body)
    assert_page_contract(fetched_page)
    assert fetched_page["id"] == page_id
    assert fetched_page["path"] == page["path"]
    return fetched_page


def main() -> None:
    state = read_cms_pages_state()
    assert state is not None, (
        "No CMS pages state found. Run this first:\n"
        "python3 -m tests.api.admin.cms_pages.00_post_create_pages"
    )

    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET PUBLIC CMS PAGE BY ID")
    get_page(session, state["public_page"])

    log("ADMIN GET SECOND CMS PAGE BY ID")
    get_page(session, state["hidden_page"])

    print("AGENT CHECK: admin get response always puts the page at data.page")
    log("ADMIN CMS PAGES GET BY ID PASSED")


if __name__ == "__main__":
    main()
