from __future__ import annotations

from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import CmsPage
from app.services.sites.context import active_site_id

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
        "nav_parent_id": None,
        "seo_title": f"{title} SEO",
        "seo_description": f"{title} SEO description",
        "content": page_content(template, title),
    }


def page_content(template: str, title: str = "Test Page") -> dict[str, Any]:
    """Valid, non-default content for `template` that names the page title."""
    normalized = template.strip().lower()
    if normalized == "media":
        return {
            "show_page_header": True,
            "page_header": {"eyebrow": "", "heading": title, "intro": f"{title} intro"},
            "source": {"mode": "filtered", "media_role": "media_image", "collection": ""},
            "display": {
                "layout_variant": "grid",
                "show_title": True,
                "show_description": False,
                "show_price": True,
                "show_collection": False,
                "show_materials": False,
            },
            "links": [],
        }
    return sections_content(SECTION_SAMPLES.get(normalized, SECTION_SAMPLES["content"])(title))


def sections_content(*sections: dict[str, Any]) -> dict[str, Any]:
    return {"schema": "page.sections.v1", "sections": list(sections)}


def section(type_: str, layout: str, content: dict[str, Any], *, id_: str = "") -> dict[str, Any]:
    return {"id": id_ or f"sec_{type_}", "type": type_, "layout": layout, "content": content}


def sent_parts(content: dict[str, Any]) -> dict[str, Any]:
    """Page content without what the server compiles into slot sections (source, CSS, settings)."""
    return {**content, "sections": [
        {"id": s.get("id"), "type": s.get("type"), "layout": s.get("layout"),
         "values": (s.get("content") or {}).get("values")}
        for s in content.get("sections", [])
    ]}


def action(label: str = "", href: str = "") -> dict[str, Any]:
    return {"label": label, "target_type": "external_url", "page_id": None, "href": href}


SECTION_SAMPLES: dict[str, Any] = {
    "home": lambda title: section(
        "slot_section", "slot_section.call_to_action", {"values": {"action": action(title, "/go")}}
    ),
    "contact": lambda title: section(
        "slot_section", "slot_section.text", {"values": {"title": title, "body": "hello@example.com"}}, id_="sec_contact"
    ),
    "content": lambda title: section(
        "slot_section", "slot_section.text", {"values": {"title": title, "body": f"{title} body"}}, id_="sec_content"
    ),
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
    defaults = {"template": "content", "published": True, "content_json": {}, "site_id": active_site_id(db)}
    page = CmsPage(**{**defaults, **fields}, path=path)
    db.add(page)
    db.commit()
    db.refresh(page)
    return page
