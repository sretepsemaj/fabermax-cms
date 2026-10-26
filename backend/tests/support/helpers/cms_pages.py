from __future__ import annotations

from httpx import Response

from tests.support.api import assert_api_error
from tests.support.payloads.cms_pages import ADMIN_PAGES_URL

URL = ADMIN_PAGES_URL
RESOURCE = "admin.pages"
MISSING_ID = 999_999


def page_url(page_id: int) -> str:
    return f"{URL}/{page_id}"


def assert_page_not_found(res: Response, action: str) -> None:
    assert_api_error(
        res,
        resource=RESOURCE,
        action=action,
        code="ADMIN_PAGE_NOT_FOUND",
        status_code=404,
    )
