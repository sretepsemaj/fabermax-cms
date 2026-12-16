"""Filling a section's slots from an outline's values: the old site's content by id, checked.

A text slot takes words of the organizer's own (short ones) or the old
site's lines by id; an image a photo or a category cover by id; a link a
page of the new site, another site or a document by id; a collection the
import's collection. The section then goes through the same checks as
one saved in the admin, with stand-ins for files stored only at apply time.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from pydantic import ValidationError

from app.cms.slot_layouts.builtin import BuiltinLayout
from app.schemas.media_vocabulary import MediaRole
from app.schemas.page_content.slot_section import SlotSection
from app.services.site_import.apply.documents import document_key
from app.services.site_import.apply.mapping import link_to
from app.services.site_import.apply.sources import SourceCatalog
from app.services.site_import.apply.specs import ApplySpec, DocumentSpec, MediaSpec

_CHECK_IMAGE = {"source": "path", "path": "/media/check.webp", "alt": "check"}


class OutlineRefused(ValueError):
    """The outline cannot be used; the message says why, for the next attempt."""


@dataclass
class OutlineContext:
    catalog: SourceCatalog
    spec: ApplySpec
    paths: set[str]
    covers: dict[str, str]
    collection: str
    categories: set[str]
    used_texts: set[str] = field(default_factory=set)
    used_documents: set[str] = field(default_factory=set)
    role: MediaRole = "content_image"
    title: str = ""


def outline_values(values: dict[str, Any], slots: list[dict[str, Any]], context: OutlineContext, where: str) -> dict[str, Any]:
    by_name = {slot["name"]: slot for slot in slots}
    unknown = sorted(set(values) - set(by_name))
    if unknown:
        raise OutlineRefused(f"{where}: no slot called {', '.join(unknown)}; its slots are {', '.join(by_name)}")
    resolved: dict[str, Any] = {}
    for name, value in values.items():
        if value in (None, "", [], {}):
            continue
        resolved[name] = _value(by_name[name], value, context, f"{where} {name}")
    return resolved


def _value(slot: dict[str, Any], value: Any, context: OutlineContext, where: str) -> Any:
    kind = slot["kind"]
    if kind in ("text", "rich_text"):
        # Its length is checked with the section, as in the admin.
        return _text(value, context, where)
    if kind == "image":
        return _image(value, context, where)
    if kind == "link":
        return _link(value, context, where)
    if kind == "list":
        if not isinstance(value, list):
            raise OutlineRefused(f"{where}: a list of items")
        return [outline_values(item if isinstance(item, dict) else {}, slot["fields"], context, where) for item in value]
    if kind == "collection":
        return _collection(value, context, where)
    raise OutlineRefused(f"{where}: unknown kind of slot")


def _text(value: Any, context: OutlineContext, where: str) -> str:
    """Words of its own (short ones), or the old site's lines by id: {"text": ["t3", "t4"]}.

    A single id ({"text": "t3"}) and words of its own wrapped the same way
    ({"text": "Pastels"}) are taken as meant.
    """
    if isinstance(value, str):
        return value.strip()
    ids = value.get("text") if isinstance(value, dict) else None
    if isinstance(ids, str):
        if ids not in context.catalog.texts:
            return ids.strip()
        ids = [ids]
    if not isinstance(ids, list) or not ids:
        raise OutlineRefused(f'{where}: text is a string or {{"text": ["t1", ...]}}')
    strange = [str(text_id) for text_id in ids if text_id not in context.catalog.texts]
    if strange:
        raise OutlineRefused(f"{where}: no text with the id {', '.join(strange)}")
    context.used_texts.update(str(text_id) for text_id in ids)
    return "\n\n".join(context.catalog.texts[str(text_id)].text for text_id in ids)


def _image(value: Any, context: OutlineContext, where: str) -> dict[str, str]:
    image_id = str(value.get("image") or "") if isinstance(value, dict) else ""
    if image_id in context.covers:
        return {"media": context.covers[image_id]}
    image = context.catalog.images.get(image_id)
    if image is None:
        raise OutlineRefused(f'{where}: an image is {{"image": "<id from images or a category cover>", "alt": "..."}}; no image {image_id!r}')
    key = f"img-{image_id}"
    if all(media.key != key for media in context.spec.media):
        alt = image.alt or str(value.get("alt") or "").strip()[:300] or context.title
        context.spec.media.append(MediaSpec(key=key, image_url=image.url, media_role=context.role, title=context.title, alt_text=alt))
    return {"media": key}


def _link(value: Any, context: OutlineContext, where: str) -> dict[str, Any]:
    if not isinstance(value, dict) or not str(value.get("label") or "").strip():
        raise OutlineRefused(f'{where}: a link is {{"label": "...", "href": "..."}} or {{"label": "...", "document": "d1"}}')
    label = str(value["label"]).strip()
    if value.get("document"):
        return {"document": _document(str(value["document"]), context, where), "label": label}
    href = str(value.get("href") or "").strip()
    if href.startswith("/"):
        page = href.split("#", 1)[0].rstrip("/") or "/"
        if page not in context.paths:
            raise OutlineRefused(f"{where}: {href} is not a page of the new site; link to a path in the outline or the collection")
    elif not href.startswith(("https://", "http://", "mailto:", "tel:", "#")):
        raise OutlineRefused(f"{where}: a link goes to a page (/about), a site (https://...), mailto: or tel:")
    return link_to(label, href)


def _document(document_id: str, context: OutlineContext, where: str) -> str:
    source = context.catalog.documents.get(document_id)
    if source is None:
        raise OutlineRefused(f"{where}: no document {document_id!r}")
    context.used_documents.add(document_id)
    existing = next((item for item in context.spec.documents if item.url == source.url), None)
    if existing is not None:
        return existing.key
    key = document_key(source.title, context.spec)
    context.spec.documents.append(DocumentSpec(key=key, url=source.url, title=source.title, extension=source.extension))
    return key


def _collection(value: Any, context: OutlineContext, where: str) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("collection") != context.collection:
        raise OutlineRefused(f'{where}: a collection is {{"collection": "{context.collection}", "category": null, "limit": 6}}')
    category = value.get("category")
    if category is not None and category not in context.categories:
        raise OutlineRefused(f"{where}: the category is null or one of {', '.join(sorted(context.categories))}")
    return {"collection": context.collection, "category": category, "limit": value.get("limit", 6)}


def check_section(section_id: str, layout: BuiltinLayout, variant: str, values: dict[str, Any], where: str) -> None:
    """The section through the same checks as one saved in the admin, with stand-ins for files."""
    try:
        SlotSection.model_validate({"id": section_id, "type": "slot_section", "layout": layout.key,
                                    "settings": {"variant": variant}, "content": {"values": _stand_ins(values)}})
    except ValidationError as exc:
        raise OutlineRefused(f"{where}: {exc.errors()[0]['msg'].removeprefix('Value error, ')}") from exc


def _stand_ins(value: Any) -> Any:
    if isinstance(value, dict):
        if set(value) == {"media"}:
            return _CHECK_IMAGE
        if set(value) == {"document", "label"}:
            return link_to(value["label"], "/media/check.pdf")
        return {name: _stand_ins(item) for name, item in value.items()}
    if isinstance(value, list):
        return [_stand_ins(item) for item in value]
    return value
