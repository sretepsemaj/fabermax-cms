from __future__ import annotations

from typing import Any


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
