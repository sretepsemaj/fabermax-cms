from __future__ import annotations

import os
import time

import requests

from tests.api._helpers import (
    assert_api_error,
    assert_api_page_data,
    assert_api_success,
    get_base_url,
    log,
    print_body,
)
from tests.api.public.cms_pages.contract import assert_page_contract


# From backend, run:
# TEST_PUBLIC_CMS_PAGE_PATH=/agent-test-cms-public python3 -m tests.api.public.cms_pages.test_get_page

BASE = get_base_url()
TIMEOUT = 10
PUBLIC_RESOURCE = "public.pages"
DEFAULT_PAGE_PATH = "/agent-test-cms-public"
DEFAULT_HIDDEN_PATH = "/agent-test-cms-hidden"


def main() -> None:
    path = os.getenv("TEST_PUBLIC_CMS_PAGE_PATH", DEFAULT_PAGE_PATH)

    log("PUBLIC CMS PAGE BY PATH RETURNS PAGE WRAPPED IN DATA.PAGE")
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

    print("AGENT CHECK: public get response always puts the page at data.page")
    print("AGENT CHECK: public by-path returns the same page contract as list items")

    hidden_path = os.getenv("TEST_HIDDEN_CMS_PAGE_PATH", DEFAULT_HIDDEN_PATH)

    log("PUBLIC CMS PAGE BY PATH HIDES SEEDED UNPUBLISHED PAGE")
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

    log("PUBLIC CMS PAGE BY PATH MISSING PAGE USES AGENT ERROR ENVELOPE")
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
    log("PUBLIC CMS PAGE GET CONTRACT PASSED")


if __name__ == "__main__":
    main()
