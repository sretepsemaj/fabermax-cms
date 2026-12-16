from __future__ import annotations

from typing import Any

from app.cms.slot_layouts.current import with_current_layouts
from app.models import CmsPage


def serialize_page_row(page: CmsPage) -> dict[str, Any]:
    """Read legacy content without schema validation or storage writes. @clause DES-TTL-1"""
    content = with_current_layouts(page.content_json or {})
    if page.template in {"content", "contact"}:
        content = {"show_page_header": True, **content}
    return {
        "id": page.id,
        "title": page.title,
        "path": page.path,
        "template": page.template,
        "published": page.published,
        "show_in_nav": page.show_in_nav,
        "show_children_as_dropdown": page.show_children_as_dropdown,
        "nav_label": page.nav_label,
        "nav_order": page.nav_order,
        "nav_parent_id": page.nav_parent_id,
        "seo_title": page.seo_title,
        "seo_description": page.seo_description,
        # Built-in sections are drawn with their template as it is now (slot_layouts/current.py).
        "content": content,
        "created_at": page.created_at,
        "updated_at": page.updated_at,
    }