"""The model input for one call: only what this section needs, never the whole site."""
from __future__ import annotations

from typing import Any

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.services.media.queries import (
    find_admin_media_by_path_db,
    get_admin_media_db,
    get_admin_media_labels_db,
)
from app.services.site_config.style_guide import get_style_guide

from .request import SectionRequest


class UnknownImage(ValueError):
    """An image key that is not in the site's media."""


def _by_key(db: Session, key: str) -> dict[str, Any]:
    try:
        return get_admin_media_db(db, key)
    except HTTPException as exc:
        raise UnknownImage(f"no image with the key {key!r} in this site's media") from exc


def _by_path(db: Session, path: str) -> dict[str, Any]:
    media = find_admin_media_by_path_db(db, path)
    if media is None:
        raise UnknownImage(f"{path} is not an image in this site's media")
    return media


def _image(media: dict[str, Any]) -> dict[str, Any]:
    return {
        "path": media["file_path"],
        "alt": media.get("alt_text") or "",
        "title": media.get("title") or "",
        "width": media.get("width"),
        "height": media.get("height"),
    }


def _collections(db: Session) -> list[dict[str, Any]]:
    labels = get_admin_media_labels_db(db)
    categories: dict[str, list[str]] = {}
    for item in labels["categories"]:
        if item["collection"]:
            categories.setdefault(item["collection"], []).append(item["value"])
    return [
        {"collection": item["value"], "pieces": item["count"], "categories": categories.get(item["value"], [])}
        for item in labels["collections"]
    ]


def build_model_input(db: Session, request: SectionRequest) -> dict[str, Any]:
    return {
        "task": "change_section" if request.current else "new_section",
        "request": request.request.strip(),
        "style_guide": get_style_guide(db).style_guide,
        "content": {
            "copy": request.copy.strip(),
            "images": [_image(_by_key(db, key)) for key in request.image_keys]
            + [_image(_by_path(db, path)) for path in request.image_paths],
        },
        "collections": _collections(db),
        "current": _current(request.current),
        "previous_attempt": None,
    }


def _current(content: dict[str, Any] | None) -> dict[str, Any] | None:
    if not content:
        return None
    return {"source": content.get("source", ""), "css": content.get("css", ""), "values": content.get("values", {})}
