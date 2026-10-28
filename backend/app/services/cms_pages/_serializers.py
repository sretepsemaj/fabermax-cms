from __future__ import annotations

from typing import Any

from app.models import CmsPage


def serialize_page_row(page: CmsPage) -> dict[str, Any]:
    return {
        "id": page.id,
        "title": page.title,
        "path": page.path,
        "template": page.template,
        "published": page.published,
        "show_in_nav": page.show_in_nav,
        "nav_label": page.nav_label,
        "nav_order": page.nav_order,
        "nav_parent_id": page.nav_parent_id,
        "seo_title": page.seo_title,
        "seo_description": page.seo_description,
        "content": page.content_json or {},
        "created_at": page.created_at,
        "updated_at": page.updated_at,
    }