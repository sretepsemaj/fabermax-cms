from __future__ import annotations

from typing import Any

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import MediaAsset
from app.services.media_assets.images import slugify

from .policies import is_public_visible
from .serializers import row_to_image_item


def _image_item(row: MediaAsset) -> dict[str, Any]:
    return row_to_image_item(row)


def _normalize_file_base(file_base: str) -> str:
    base = str(file_base or "").strip()

    if "/" in base or "\\" in base:
        raise HTTPException(400, "Invalid file name")

    if base.endswith(".json") or base.endswith(".webp"):
        base = base.rsplit(".", 1)[0]

    return base


def _safe_limit(value: int, *, default: int = 24, maximum: int = 100) -> int:
    try:
        limit = int(value)
    except Exception:
        limit = default

    if limit <= 0:
        return default

    return min(limit, maximum)


def _safe_offset(value: int, *, default: int = 0) -> int:
    try:
        offset = int(value)
    except Exception:
        offset = default

    return max(0, offset)


def list_image_rows_db(db: Session) -> list[MediaAsset]:
    return list(
        db.execute(
            select(MediaAsset)
            .where(MediaAsset.is_deleted.is_(False))
            .order_by(MediaAsset.id.desc())
        )
        .scalars()
        .all()
    )


def list_images_db(
    db: Session,
    *,
    limit: int = 24,
    offset: int = 0,
) -> list[dict[str, Any]]:
    safe_limit = _safe_limit(limit)
    safe_offset = _safe_offset(offset)

    rows = list(
        db.execute(
            select(MediaAsset)
            .where(MediaAsset.is_deleted.is_(False))
            .order_by(MediaAsset.id.desc())
            .limit(safe_limit)
            .offset(safe_offset)
        )
        .scalars()
        .all()
    )

    return [_image_item(row) for row in rows]


def list_public_images_db(db: Session) -> list[dict[str, Any]]:
    rows = list_image_rows_db(db)
    return [_image_item(row) for row in rows if is_public_visible(row)]


def list_public_featured_images_db(
    db: Session,
    *,
    limit: int = 12,
) -> list[dict[str, Any]]:
    safe_limit = _safe_limit(limit, default=12, maximum=50)

    rows = list(
        db.execute(
            select(MediaAsset)
            .where(
                MediaAsset.is_deleted.is_(False),
                MediaAsset.is_published.is_(True),
                MediaAsset.is_featured.is_(True),
                func.lower(func.coalesce(MediaAsset.category, "")) != "portrait",
                func.lower(func.coalesce(MediaAsset.category, "")) != "story",
            )
            .order_by(MediaAsset.id.desc())
            .limit(safe_limit)
        )
        .scalars()
        .all()
    )

    return [_image_item(row) for row in rows]


def get_image_db(db: Session, file_base: str) -> dict[str, Any]:
    base = _normalize_file_base(file_base)

    row = db.execute(
        select(MediaAsset).where(MediaAsset.file_key == base)
    ).scalar_one_or_none()

    if row is None:
        raise HTTPException(404, "Image not found")

    return _image_item(row)


def get_public_image_by_path_db(
    db: Session,
    section: str,
    category: str,
    slug: str,
) -> dict[str, Any]:
    sec = slugify(str(section or "").strip())
    cat = slugify(str(category or "").strip())
    s = str(slug or "").strip().lower()

    if not sec or not cat or not s:
        raise HTTPException(404, "Image not found")

    if "/" in sec or "\\" in sec or "/" in cat or "\\" in cat or "/" in s or "\\" in s:
        raise HTTPException(400, "Invalid path")

    row = db.execute(
        select(MediaAsset).where(
            MediaAsset.section == sec,
            MediaAsset.category == cat,
            func.lower(MediaAsset.slug) == s,
            MediaAsset.is_deleted.is_(False),
        )
    ).scalar_one_or_none()

    if row is None or not is_public_visible(row):
        raise HTTPException(404, "Image not found")

    return _image_item(row)