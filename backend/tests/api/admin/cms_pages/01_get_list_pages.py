from __future__ import annotations

from tests.api._helpers import (
    assert_api_list_data,
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.cms_pages.cms_pages_state import read_cms_pages_state
from tests.api.admin.cms_pages.page_contract import assert_page_contract


# From backend, run:
# python3 -m tests.api.admin.cms_pages.01_get_list_pages

BASE = get_base_url()
TIMEOUT = 10
ADMIN_RESOURCE = "admin.pages"


def main() -> None:
    state = read_cms_pages_state()
    assert state is not None, (
        "No CMS pages state found. Run this first:\n"
        "python3 -m tests.api.admin.cms_pages.00_post_create_pages"
    )

    session = login_admin(base=BASE, timeout=TIMEOUT)

    log("ADMIN GET LIST CMS PAGES")
    res = session.get(f"{BASE}/api/admin/v1/pages", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="list")
    items = assert_api_list_data(body)

    for item in items:
        assert_page_contract(item)

    paths = [item["path"] for item in items]
    assert state["public_page"]["path"] in paths, "Admin list should include public test page"
    assert state["hidden_page"]["path"] in paths, "Admin list should include second test page"

    print("AGENT CHECK: admin list uses data.items and meta.count")
    print("AGENT CHECK: admin list includes pages created by 00_post_create_pages")
    log("ADMIN CMS PAGES GET LIST PASSED")


if __name__ == "__main__":
    main()
