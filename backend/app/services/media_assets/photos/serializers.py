from __future__ import annotations

import json

from app.models import MediaAsset


def row_to_image_item(row: MediaAsset) -> dict:
    tags: object = []
    materials: object = []

    try:
        tags = json.loads(row.tags_json or "[]")
    except Exception:
        tags = []

    try:
        materials = json.loads(row.materials_json or "[]")
    except Exception:
        materials = []

    return {
        "id": str(row.legacy_id or row.id),
        "file": row.file_key,
        "section": getattr(row, "section", None) or None,
        "slug": row.slug or None,

        # snake_case starts here
        "canonical_path": getattr(row, "canonical_path", None) or None,
        "url_locked": bool(getattr(row, "url_locked", True)),

        "webp": row.webp_path,
        "thumb": row.thumb_path,

        "updated_at": row.updated_at.isoformat()
        if getattr(row, "updated_at", None)
        else None,

        "title": row.title or None,
        "description": row.description or None,
        "price": row.price,
        "category": row.category,

        "tags": tags if isinstance(tags, list) else [],
        "materials": materials if isinstance(materials, list) else [],

        "is_published": bool(row.is_published),
        "is_featured": bool(row.is_featured),
    }
