"""What the import organizer is sent: the old site's content by id, the templates and the starter.

Built from the import plan and code only; nothing is read from the database.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS, BuiltinLayout
from app.cms.slot_layouts.html import compile_layout
from app.cms.starters import SiteStarter
from app.schemas.site_import import ImportPlan
from app.services.site_import.apply.mapping import gallery_page
from app.services.site_import.apply.onto_starter import build_collection_spec
from app.services.site_import.apply.outline import CollectionTarget
from app.services.site_import.apply.sources import source_catalog
from app.services.site_import.apply.specs import ApplySpec


def build_model_input(
    plan: ImportPlan, starter: SiteStarter, target: CollectionTarget, *, site_name: str, contact_email: str | None,
) -> dict[str, Any]:
    spec, categories = build_collection_spec(
        plan, starter, collection=target.key, collection_label=target.label, galleries_as_series=target.galleries_as_series,
    )
    fixed = [] if target.galleries_as_series else [gallery_page(page, ApplySpec(), 0) for page in plan.pages if page.kind == "gallery"]
    return {
        "task": "Plan the new site from the old site's pages.",
        "site": {"name": site_name or plan.site_title, "business": starter.label, "style_guide": starter.style_guide,
                 "contact_email": contact_email or "", "old_address": plan.source_url},
        "starter": [{"title": page.title, "path": page.path,
                     "sections": [f"{section.layout.removeprefix('slot_section.')} ({section.variant})" for section in page.sections]}
                    for page in starter.pages],
        "templates": [_template(layout) for layout in BUILTIN_LAYOUTS.values()],
        "collection": {
            "key": target.key, "label": target.label, "path": f"/{target.key}",
            "categories": [
                {"key": page.path.rsplit("/", 1)[-1], "title": page.title, "path": page.path,
                 "pieces": sum(1 for media in spec.media if media.category == page.path.rsplit("/", 1)[-1]),
                 "cover": f"c{number}" if key else None}
                for number, (page, key) in enumerate(categories, start=1)
            ],
        } if categories else None,
        "fixed_pages": [{"path": page.path, "title": page.title} for page in fixed],
        "source_pages": _source_pages(plan),
    }


def _template(layout: BuiltinLayout) -> dict[str, Any]:
    return {
        "template": layout.key.removeprefix("slot_section."),
        "label": layout.label,
        "for": layout.description,
        "looks": {variant.key: variant.label for variant in layout.variants},
        "slots": [_slot(slot, layout.hints, "") for slot in compile_layout(layout.source).slots],
    }


def _slot(slot: dict[str, Any], hints: Mapping[str, str], parent: str) -> dict[str, Any]:
    name = f"{parent}.{slot['name']}" if parent else slot["name"]
    described: dict[str, Any] = {"name": slot["name"], "kind": slot["kind"]}
    if hints.get(name):
        described["hint"] = hints[name]
    if slot.get("fields"):
        described["fields"] = [_slot(field, hints, name) for field in slot["fields"]]
    return described


def _source_pages(plan: ImportPlan) -> list[dict[str, Any]]:
    catalog = source_catalog(plan)
    pages = []
    for page in catalog.pages:
        pages.append({
            "path": page.path,
            "title": page.title,
            "kind": page.kind,
            "text": [{"id": text.id, "type": text.type, "length": len(text.text), "text": text.text}
                     for text in catalog.texts.values() if text.page == page.path],
            "images": [{"id": image.id, "description": image.alt, "under_heading": image.under, "after_line": image.after}
                       for image in catalog.images.values() if image.page == page.path],
            "documents": [{"id": document.id, "title": document.title}
                          for document in catalog.documents.values() if document.page == page.path],
            "links": [{"text": link.text, "href": link.href} for link in page.links],
            "emails": page.emails,
            "phones": page.phones,
        })
    return pages
