from __future__ import annotations

from typing import Any

from app.models import Media


def row_to_media_public_read(row: Media) -> dict[str, Any]:
    """Fields of MediaPublicRead. No deletion or editorial state."""
    return {
        "id": row.id,
        "file_key": row.file_key,
        "media_type": row.media_type,
        "media_role": row.media_role,
        "is_featured": row.is_featured,

        "file_path": row.file_path,
        "thumb_path": row.thumb_path,
        "mime_type": row.mime_type,
        "file_size": row.file_size,
        "width": row.width,
        "height": row.height,

        "title": row.title,
        "description": row.description,
        "alt_text": row.alt_text,
        "price": row.price,
        "size": row.size,
        "detail_display_preset": row.detail_display_preset,

        "collection": row.collection,
        "category": row.category,
        "slug": row.slug,
        "sort_order": row.sort_order,

        "tags": list(row.tags_json),
        "materials": list(row.materials_json),

        "created_at": row.created_at,
        "updated_at": row.updated_at,
    }


def row_to_media_read(row: Media) -> dict[str, Any]:
    """Fields of MediaRead: the public fields plus status and soft delete."""
    return {
        **row_to_media_public_read(row),
        "status": row.status,
        "is_deleted": row.is_deleted,
        "deleted_at": row.deleted_at,
    }
