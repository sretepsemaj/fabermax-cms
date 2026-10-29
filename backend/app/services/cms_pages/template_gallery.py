"""The templates reference page: every built-in template in every look, with sample content.

It is how FaberMax checks a template's design across sites and themes, and
how an operator shows a customer what there is. Sample words come from
each template's examples; photos and collections from the site itself, so
each site's gallery looks like that site. Built by
utils/scripts/template_gallery.py; see orion/workflows/templates-plan.md (T2).
"""
from __future__ import annotations

import re
from itertools import cycle
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS, BuiltinLayout
from app.cms.slot_layouts.html import compile_layout
from app.models import CmsPage
from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate
from app.services.cms_pages.commands import create_admin_page_db, update_admin_page_db
from app.services.media.queries import get_admin_media_labels_db, list_admin_media_db
from app.services.sites.context import active_site_id

GALLERY_PATH = "/templates"
# How many items a sample list gets.
_LIST_LENGTH = {"photos": 6, "questions": 4}


class _Samples:
    """Sample values for slots, from a template's examples and the site's photos."""

    def __init__(self, layout: BuiltinLayout, photos: cycle[dict[str, Any]] | None, collection: str) -> None:
        self.layout, self.photos, self.collection = layout, photos, collection

    def values(self, slots: list[dict[str, Any]], prefix: str = "") -> dict[str, Any]:
        values = {}
        for slot in slots:
            value = self.value(slot, f"{prefix}{slot['name']}")
            if value not in (None, "", []):
                values[slot["name"]] = value
        return values

    def value(self, slot: dict[str, Any], path: str) -> Any:
        example = self.layout.examples.get(path, "")
        kind = slot["kind"]
        if kind in {"text", "rich_text"}:
            return example
        if kind == "image":
            return next(self.photos) if self.photos else None
        if kind == "link":
            return _link(example or "Learn more")
        if kind == "collection":
            return {"collection": self.collection, "category": None, "limit": 6} if self.collection else None
        count = _LIST_LENGTH.get(slot["name"], 3)
        return [self.values(slot["fields"], f"{path}.") for _ in range(count)]


def _link(label: str) -> dict[str, Any]:
    if "@" in label:
        href = f"mailto:{label}"
    elif re.fullmatch(r"[\d ()+.-]{7,}", label):
        href = "tel:" + re.sub(r"[^\d+]", "", label)
    else:
        href = "#"
    return {"label": label, "target_type": "external_url", "page_id": None, "href": href}


def gallery_sections_db(db: Session) -> list[dict[str, Any]]:
    """One section per template and look, in the editor's order."""
    images = [item for item in list_admin_media_db(db) if item.get("file_path") and item.get("media_type", "image") == "image"]
    photos = cycle([{"source": "path", "path": item["file_path"], "alt": item.get("alt_text") or item.get("title") or "A photo"}
                    for item in images[:12]]) if images else None
    collections = get_admin_media_labels_db(db)["collections"]
    collection = collections[0]["value"] if collections else ""
    sections = []
    for layout in BUILTIN_LAYOUTS.values():
        values = _Samples(layout, photos, collection).values(compile_layout(layout.source).slots)
        for variant in layout.variants:
            sections.append({
                "id": f"tpl_{layout.key.removeprefix('slot_section.')}_{variant.key}",
                "type": "slot_section",
                "layout": layout.key,
                "settings": {"variant": variant.key},
                "content": {"values": values},
            })
    return sections


def write_template_gallery_db(db: Session) -> str:
    """Creates or refreshes the site's templates page, out of the menu; returns its path."""
    content = {"schema": "page.sections.v1", "sections": gallery_sections_db(db)}
    page = db.execute(
        select(CmsPage).where(CmsPage.site_id == active_site_id(db), CmsPage.path == GALLERY_PATH)
    ).scalar_one_or_none()
    if page is None:
        create_admin_page_db(db, CmsPageCreate.model_validate({
            "title": "Templates", "path": GALLERY_PATH, "template": "content",
            "published": True, "show_in_nav": False, "content": content,
        }))
    else:
        update_admin_page_db(db, page, CmsPageUpdate(content=content))
    return GALLERY_PATH
