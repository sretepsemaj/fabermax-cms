from __future__ import annotations

import os

import requests

from tests.api._helpers import (
    assert_api_list_data,
    assert_api_success,
    get_base_url,
    log,
    print_body,
)
from tests.api.public.cms_pages.contract import assert_page_contract


# From backend, run:
# python3 -m tests.api.public.cms_pages.test_list_pages

BASE = get_base_url()
TIMEOUT = 10
PUBLIC_RESOURCE = "public.pages"
DEFAULT_PUBLIC_PATH = "/agent-test-cms-public"
DEFAULT_HIDDEN_PATH = "/agent-test-cms-hidden"


def main() -> None:
    log("PUBLIC CMS PAGES LIST RETURNS STABLE AGENT ENVELOPE")
    res = requests.get(f"{BASE}/api/public/v1/pages", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=PUBLIC_RESOURCE, action="list")
    items = assert_api_list_data(body)

    for item in items:
        assert_page_contract(item)
        assert item["published"] is True, "Public list should only expose published pages"

    public_path = os.getenv("TEST_PUBLIC_CMS_PAGE_PATH", DEFAULT_PUBLIC_PATH)
    hidden_path = os.getenv("TEST_HIDDEN_CMS_PAGE_PATH", DEFAULT_HIDDEN_PATH)
    paths = [item["path"] for item in items]
    assert public_path in paths, "Seeded published page should appear in public list"
    assert hidden_path not in paths, "Seeded unpublished page should not appear in public list"

    print("AGENT CHECK: public pages list uses ok/data/meta/error")
    print("AGENT CHECK: public pages list payload always uses data.items")
    print("AGENT CHECK: public pages meta.count matches len(data.items)")
    print("AGENT CHECK: seeded published page appears in public list")
    print("AGENT CHECK: seeded unpublished page is hidden from public list")
    log("PUBLIC CMS PAGES LIST CONTRACT PASSED")


if __name__ == "__main__":
    main()
