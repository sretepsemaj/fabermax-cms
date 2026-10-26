from __future__ import annotations

from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import CmsPage

ADMIN_PAGES_URL = "/api/admin/v1/pages"


def page_payload(
    path: str,
    *,
    title: str = "Test Page",
    template: str = "content",
    published: bool = True,
    nav_order: int | None = 1,
) -> dict[str, Any]:
    """A valid POST /pages body that sets every field."""
    return {
        "title": title,
        "path": path,
        "template": template,
        "published": published,
        "show_in_nav": True,
        "nav_label": title,
        "nav_order": nav_order,
        "seo_title": f"{title} SEO",
        "seo_description": f"{title} SEO description",
        "content": {
            "sections": [
                {"layout": "centered", "heading": title, "body": f"{title} body"},
            ]
        },
    }


# A PATCH /pages/{id} body that hides a page, as the old flow did.
PAGE_HIDE_UPDATE: dict[str, Any] = {
    "published": False,
    "show_in_nav": False,
    "nav_label": None,
    "title": "Hidden Updated",
}


def create_page(client: TestClient, payload: dict[str, Any]) -> dict[str, Any]:
    """Create a page through the admin API and return it; fails on any error."""
    res = client.post(ADMIN_PAGES_URL, json=payload)
    assert res.status_code == 201, res.text
    return res.json()["data"]["page"]


# Stored values the API would refuse today but the columns allow, as older or
# hand-edited rows may hold: an empty title and an SEO title over 70 characters.
LEGACY_PAGE_FIELDS: dict[str, Any] = {"title": "", "seo_title": "x" * 120}


def seed_page_row(db: Session, path: str, **fields: Any) -> CmsPage:
    """Insert a page directly, bypassing API validation, and return it."""
    page = CmsPage(path=path, template="content", published=True, content_json={}, **fields)
    db.add(page)
    db.commit()
    db.refresh(page)
    return page
