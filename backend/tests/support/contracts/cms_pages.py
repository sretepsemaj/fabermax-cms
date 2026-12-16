from __future__ import annotations

from typing import Any

PAGE_KEYS = {
    "id",
    "title",
    "path",
    "template",
    "published",
    "show_in_nav",
    "show_children_as_dropdown",
    "nav_label",
    "nav_order",
    "nav_parent_id",
    "seo_title",
    "seo_description",
    "content",
    "created_at",
    "updated_at",
}
PAGE_STR_KEYS = {"title", "path", "template", "created_at", "updated_at"}
PAGE_BOOL_KEYS = {"published", "show_in_nav", "show_children_as_dropdown"}
PAGE_OPTIONAL_STR_KEYS = {"nav_label", "seo_title", "seo_description"}
DELETE_KEYS = {"deleted", "id"}


def assert_page_contract(page: Any) -> None:
    """A CMS page as returned by the admin and public page endpoints."""
    assert isinstance(page, dict), "page must be an object"
    assert set(page.keys()) == PAGE_KEYS, (
        f"page keys mismatch: missing {PAGE_KEYS - set(page)}, "
        f"extra {set(page) - PAGE_KEYS}"
    )

    assert isinstance(page["id"], int)
    for key in PAGE_STR_KEYS:
        assert isinstance(page[key], str), f"{key} must be a string"
    for key in PAGE_BOOL_KEYS:
        assert isinstance(page[key], bool), f"{key} must be a bool"
    for key in PAGE_OPTIONAL_STR_KEYS:
        assert page[key] is None or isinstance(page[key], str), (
            f"{key} must be a string or null"
        )
    assert page["nav_order"] is None or isinstance(page["nav_order"], int)
    assert page["nav_parent_id"] is None or isinstance(page["nav_parent_id"], int)
    assert isinstance(page["content"], dict), "content must be an object"
    assert page["path"].startswith("/"), "path must start with /"


def assert_page_data(data: Any) -> dict[str, Any]:
    """`data` of a single-page response: `{"page": {...}}`."""
    assert isinstance(data, dict), "page response data must be an object"
    assert set(data.keys()) == {"page"}, f"page data keys mismatch: {set(data)}"
    assert_page_contract(data["page"])
    return data["page"]


def assert_page_list_data(body: dict[str, Any]) -> list[dict[str, Any]]:
    """`data` of a page list response: `{"items": [...]}` counted by meta.count."""
    data = body["data"]
    assert isinstance(data, dict), "list data must be an object"
    assert set(data.keys()) == {"items"}, f"list data keys mismatch: {set(data)}"

    items = data["items"]
    assert isinstance(items, list), "data.items must be a list"
    assert body["meta"]["count"] == len(items), "meta.count must equal len(items)"
    for item in items:
        if body["meta"]["resource"] == "admin.pages":
            assert isinstance(item["seo_unchecked"], bool)
            assert_page_contract({key: value for key, value in item.items() if key != "seo_unchecked"})
        else:
            assert_page_contract(item)
    return items


def assert_page_delete_data(data: Any, *, page_id: int) -> None:
    assert isinstance(data, dict), "delete data must be an object"
    assert set(data.keys()) == DELETE_KEYS, f"delete keys mismatch: {set(data)}"
    assert data["deleted"] is True
    assert data["id"] == page_id
