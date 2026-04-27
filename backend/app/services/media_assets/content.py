from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

from fastapi import HTTPException
from sqlalchemy import desc, or_, select
from sqlalchemy.orm import Session

from app.models import MediaAsset
from app.services.media_assets.images import (
    ALLOWED_CONTENT_TYPES,
    open_uploaded_image,
    save_webp,
    slugify,
)
from app.services.media_assets.storage import get_content_media_dirs

WEBP_DIR, THUMB_DIR = get_content_media_dirs()


def _file_key_from_title(title: str | None) -> str:
    safe_title = slugify(title or "image")
    return f"content-{safe_title}-{uuid.uuid4().hex}"


def _slug_from_title_or_filename(title: str | None, filename: str | None) -> str:
    if title and title.strip():
        return slugify(title)

    stem = Path(filename).stem if filename else ""
    return slugify(stem or "image")


def _row_to_content_media_item(row: MediaAsset) -> dict[str, Any]:
    return {
        "id": row.id,
        "file_key": row.file_key,
        "section": row.section or "content",
        "asset_type": row.asset_type,
        "title": row.title or "",
        "description": row.description or "",
        "webp_path": row.webp_path or "",
        "thumb_path": row.thumb_path or "",
        "slug": row.slug or "",
        "canonical_path": row.canonical_path or "",
        "is_published": bool(row.is_published),
    }


def _row_to_content_media_list_item(row: MediaAsset) -> dict[str, Any]:
    return {
        **_row_to_content_media_item(row),
        "created_at": row.created_at,
    }


def process_content_media_upload_db(
    db: Session,
    *,
    content_type: str | None,
    filename: str | None,
    raw: bytes,
    title: str | None,
    description: str | None,
    alt_text: str | None = None,
) -> dict[str, Any]:
    if content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(400, "Only JPEG/PNG supported")

    if not raw:
        raise HTTPException(400, "Missing image")

    img = open_uploaded_image(raw)

    file_key = _file_key_from_title(title)
    slug = _slug_from_title_or_filename(title, filename)

    webp_path = WEBP_DIR / f"{file_key}.webp"
    thumb_path = THUMB_DIR / f"{file_key}.webp"

    save_webp(img, webp_path, max_w=2400, quality=84)
    save_webp(img, thumb_path, max_w=640, quality=76)

    row = MediaAsset(
        legacy_id=None,
        file_key=file_key,
        asset_type="content_image",
        original_path=None,
        webp_path=f"/media/content/webp/{webp_path.name}",
        thumb_path=f"/media/content/thumb/{thumb_path.name}",
        section="content",
        slug=slug,
        canonical_path="",
        url_locked=True,
        title=str(title or slug or "Image"),
        description=str(description or alt_text or ""),
        price=None,
        category=None,
        tags_json="[]",
        materials_json="[]",
        is_published=True,
        is_featured=False,
        is_deleted=False,
    )

    db.add(row)
    db.commit()
    db.refresh(row)

    return _row_to_content_media_item(row)


def list_content_media_db(
    db: Session,
    *,
    limit: int = 24,
    offset: int = 0,
    q: str | None = None,
) -> list[dict[str, Any]]:
    safe_limit = max(1, min(int(limit or 24), 100))
    safe_offset = max(0, int(offset or 0))

    stmt = (
        select(MediaAsset)
        .where(MediaAsset.section == "content", MediaAsset.is_deleted.is_(False))
        .order_by(desc(MediaAsset.created_at), desc(MediaAsset.id))
        .limit(safe_limit)
        .offset(safe_offset)
    )

    query = (q or "").strip()
    if query:
        like = f"%{query}%"
        stmt = stmt.where(
            or_(
                MediaAsset.title.ilike(like),
                MediaAsset.slug.ilike(like),
                MediaAsset.description.ilike(like),
            )
        )

    rows = list(db.execute(stmt).scalars().all())

    return [_row_to_content_media_list_item(row) for row in rows]