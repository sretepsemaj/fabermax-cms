"""What the interpreter is sent for one request, and the refs its answer is read back with.

Only this page and short summaries of the site: its pages for links, its
photos, its collections. Sections are named s1, s2... and photos m1, m2...;
long text is shortened, as the interpreter never repeats it.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from sqlalchemy.orm import Session

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.services.cms_pages.queries import list_admin_pages_db
from app.services.media.queries import get_admin_media_labels_db, list_admin_media_db
from app.services.orion.templates_catalog import template_catalog
from app.services.site_config.style_guide import get_style_guide
from app.services.sites.context import active_site

# Photos offered: those placed on pages, newest first; a collection's pieces are shown through a
# collection slot instead, so a site with hundreds of pieces stays a short list.
MAX_IMAGES = 60
_SHORT_TEXT = 160


@dataclass
class PageRequest:
    request: str
    title: str
    path: str
    # The page's sections as the editor has them now, saved or not.
    sections: list[dict[str, Any]]


@dataclass
class Refs:
    sections: dict[str, dict[str, Any]] = field(default_factory=dict)
    images: dict[str, dict[str, Any]] = field(default_factory=dict)
    pages: set[str] = field(default_factory=set)
    collections: dict[str, list[str]] = field(default_factory=dict)


def build_model_input(db: Session, request: PageRequest) -> tuple[dict[str, Any], Refs]:
    refs = Refs()
    refs.pages = {page["path"] for page in list_admin_pages_db(db)}
    refs.collections = _collections(db)
    on_page = _image_paths(request.sections)
    media = [item for item in list_admin_media_db(db) if item.get("media_role") != "site_logo"]
    chosen = [item for item in media if item["file_path"] in on_page]
    chosen += [item for item in media if not item.get("collection") and item["file_path"] not in on_page][: MAX_IMAGES - len(chosen)]
    for number, item in enumerate(chosen, start=1):
        refs.images[f"m{number}"] = item
    by_path = {item["file_path"]: ref for ref, item in refs.images.items()}
    sections = []
    for number, section in enumerate(request.sections, start=1):
        ref = f"s{number}"
        refs.sections[ref] = section
        sections.append(_describe(ref, section, by_path))
    site = active_site(db)
    model_input = {
        "request": request.request.strip(),
        "site": {
            "name": site.name,
            "style_guide": get_style_guide(db).style_guide,
            "pages": [{"path": page["path"], "title": page["title"]} for page in list_admin_pages_db(db)],
        },
        "page": {"title": request.title, "path": request.path, "sections": sections},
        "templates": template_catalog(),
        "images": [{"id": ref, "title": item.get("title") or "", "description": item.get("alt_text") or "",
                    "collection": item.get("collection")} for ref, item in refs.images.items()],
        "collections": [{"collection": name, "categories": categories} for name, categories in refs.collections.items()],
        "previous_attempt": None,
    }
    return model_input, refs


def _collections(db: Session) -> dict[str, list[str]]:
    labels = get_admin_media_labels_db(db)
    found: dict[str, list[str]] = {item["value"]: [] for item in labels["collections"]}
    for item in labels["categories"]:
        if item["collection"] in found:
            found[item["collection"]].append(item["value"])
    return found


def _describe(ref: str, section: dict[str, Any], by_path: dict[str, str]) -> dict[str, Any]:
    layout = BUILTIN_LAYOUTS.get(str(section.get("layout") or ""))
    if section.get("type") != "slot_section" or layout is None:
        return {"ref": ref, "template": "other", "kind": section.get("type"), "summary": _short(_first_text(section.get("content")))}
    values = (section.get("content") or {}).get("values") or {}
    return {"ref": ref, "template": layout.key.removeprefix("slot_section."),
            "variant": (section.get("settings") or {}).get("variant") or layout.default_variant,
            "values": _summary(values, by_path)}


def _summary(value: Any, by_path: dict[str, str]) -> Any:
    if isinstance(value, str):
        return _short(value)
    if isinstance(value, list):
        return [_summary(item, by_path) for item in value]
    if isinstance(value, dict):
        if value.get("source") == "path" and "path" in value:
            return {"image": by_path.get(value["path"], "a photo"), "alt": value.get("alt", "")}
        return {name: _summary(item, by_path) for name, item in value.items()}
    return value


def _short(text: str) -> str:
    return text if len(text) <= _SHORT_TEXT else f"{text[:_SHORT_TEXT]}... ({len(text)} characters)"


def _first_text(content: Any) -> str:
    if isinstance(content, dict):
        for value in content.values():
            found = _first_text(value)
            if found:
                return found
    return content if isinstance(content, str) else ""


def _image_paths(value: Any) -> set[str]:
    if isinstance(value, dict):
        found = {value["path"]} if value.get("source") == "path" and isinstance(value.get("path"), str) else set()
        return found.union(*(_image_paths(item) for item in value.values()))
    if isinstance(value, list):
        return set().union(*(_image_paths(item) for item in value)) if value else set()
    return set()
