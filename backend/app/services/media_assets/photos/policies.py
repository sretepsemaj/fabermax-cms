from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import MediaAsset


def is_public_visible(row: MediaAsset) -> bool:
    cat = str(getattr(row, "category", "") or "").strip().lower()
    if cat in {"portrait", "story"}:
        return False
    return bool(getattr(row, "is_published", False))


def featured_count_excluding_db(db: Session, *, exclude_file: str | None = None) -> int:
    stmt = select(func.count(MediaAsset.id)).where(
        MediaAsset.is_published.is_(True),
        MediaAsset.is_featured.is_(True),
        func.lower(func.coalesce(MediaAsset.category, "")) != "portrait",
    )
    if exclude_file:
        stmt = stmt.where(MediaAsset.file_key != exclude_file)
    return int(db.execute(stmt).scalar_one() or 0)


def enforce_featured_limit_db(
    db: Session,
    *,
    making_featured: bool,
    exclude_file: str | None = None,
) -> None:
    if not making_featured:
        return
    if featured_count_excluding_db(db, exclude_file=exclude_file) >= 8:
        raise HTTPException(
            400, "Max 8 featured items reached. Unfeature another item first."
        )
