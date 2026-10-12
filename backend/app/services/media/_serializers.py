from __future__ import annotations

import json

from app.models import Media


def _safe_json_list(value: str | None) -> list:
    try:
        parsed = json.loads(value or "[]")
        return parsed if isinstance(parsed, list) else []
    except (TypeError, json.JSONDecodeError):
        return []


def _safe_json_dict(value: str | None) -> dict:
    try:
        parsed = json.loads(value or "{}")
        return parsed if isinstance(parsed, dict) else {}
    except (TypeError, json.JSONDecodeError):
        return {}


def normalize_detail_display_preset(value: str | None) -> str:
    normalized = str(value or "").strip().lower().replace("-", "_").replace(" ", "_")
    return normalized if normalized in {"vertical", "horizontal", "square"} else "square"


def row_to_media_item(row: Media) -> dict:
    metadata = _safe_json_dict(row.metadata_json)
    return {
        "id": str(row.id),
        "file_key": row.file_key,
        "media_type": row.media_type,
        "media_role": row.media_role,
        "status": row.status,
        "is_featured": bool(row.is_featured),

        "file_path": row.file_path,
        "thumb_path": row.thumb_path,
        "mime_type": row.mime_type,
        "file_size": row.file_size,
        "width": row.width,
        "height": row.height,

        "slug": row.slug or None,
        "title": row.title or "",
        "description": row.description or "",

        "collection": row.collection or None,
        "category": row.category or None,
        "sort_order": row.sort_order,

        "price": row.price,
        "detail_display_preset": normalize_detail_display_preset(metadata.get("detail_display_preset")),

        "tags": _safe_json_list(row.tags_json),
        "materials": _safe_json_list(row.materials_json),

        "is_deleted": bool(row.is_deleted),

        "deleted_at": row.deleted_at.isoformat() if row.deleted_at else None,

        "updated_at": row.updated_at.isoformat(),
    }
