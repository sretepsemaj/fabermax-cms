from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import MAX_FEATURED_ASSETS
from app.models import Asset


def is_public_visible(row: Asset) -> bool:
    return row.status == "published" and not row.is_deleted


def featured_count_excluding_db(db: Session, *, exclude_file_key: str | None = None) -> int:
    stmt = select(func.count(Asset.id)).where(
        Asset.status == "published",
        Asset.is_featured.is_(True),
        Asset.is_deleted.is_(False),
    )

    if exclude_file_key:
        stmt = stmt.where(Asset.file_key != exclude_file_key)

    return int(db.execute(stmt).scalar_one() or 0)


def enforce_featured_limit_db(
    db: Session,
    *,
    making_featured: bool,
    exclude_file_key: str | None = None,
) -> None:
    if not making_featured:
        return

    if featured_count_excluding_db(db, exclude_file_key=exclude_file_key) >= MAX_FEATURED_ASSETS:
        raise HTTPException(
            400,
            f"Max {MAX_FEATURED_ASSETS} featured assets reached. Unfeature another asset first.",
        )