from __future__ import annotations

import json

from app.models import Asset


def _safe_json_list(value: str | None) -> list:
    try:
        parsed = json.loads(value or "[]")
        return parsed if isinstance(parsed, list) else []
    except Exception:
        return []


def row_to_asset_item(row: Asset) -> dict:
    return {
        "id": str(row.id),
        "file_key": row.file_key,
        "asset_type": row.asset_type,
        "asset_role": row.asset_role,
        "status": row.status,
        "is_featured": bool(row.is_featured),

        "file_path": row.file_path,
        "thumb_path": row.thumb_path,

        "slug": row.slug or None,
        "title": row.title or "",
        "description": row.description or "",

        "collection": row.collection or None,
        "category": row.category or None,
        "sort_order": row.sort_order,

        "price": row.price,

        "tags": _safe_json_list(row.tags_json),
        "materials": _safe_json_list(row.materials_json),

        "is_deleted": bool(row.is_deleted),

        "deleted_at": row.deleted_at.isoformat()
        if getattr(row, "deleted_at", None)
        else None,

        "updated_at": row.updated_at.isoformat()
        if getattr(row, "updated_at", None)
        else None,
    }