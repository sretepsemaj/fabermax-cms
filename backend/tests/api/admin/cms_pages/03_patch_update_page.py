from __future__ import annotations

from tests.api._helpers import (
    assert_api_page_data,
    assert_api_success,
    get_base_url,
    log,
    login_admin,
    print_body,
)
from tests.api.admin.cms_pages.cms_pages_state import (
    STATE_PATH,
    read_cms_pages_state,
    write_cms_pages_state,
)
from tests.api.admin.cms_pages.page_contract import assert_page_contract


# From backend, run:
# python3 -m tests.api.admin.cms_pages.03_patch_update_page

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
    hidden_page = state["hidden_page"]

    log("ADMIN PATCH UPDATE SECOND CMS PAGE TO UNPUBLISHED")
    res = session.patch(
        f"{BASE}/api/admin/v1/pages/{hidden_page['id']}",
        json={
            "published": False,
            "show_in_nav": False,
            "nav_label": None,
            "title": "Agent Test CMS Hidden Updated",
        },
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=ADMIN_RESOURCE, action="update")
    updated_page = assert_api_page_data(body)
    assert_page_contract(updated_page)
    assert updated_page["id"] == hidden_page["id"]
    assert updated_page["path"] == hidden_page["path"]
    assert updated_page["published"] is False
    assert updated_page["show_in_nav"] is False
    assert updated_page["nav_label"] is None

    state["hidden_page"]["updated_to_unpublished"] = True
    write_cms_pages_state(state)

    print(f"AGENT CHECK: updated CMS pages state at {STATE_PATH}")
    print("AGENT CHECK: public tests can now verify hidden page visibility")
    log("ADMIN CMS PAGES PATCH UPDATE PASSED")


if __name__ == "__main__":
    main()
