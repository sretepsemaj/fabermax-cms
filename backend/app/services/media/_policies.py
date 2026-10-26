from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import MAX_FEATURED_MEDIA
from app.models import Media
from app.services.sites.context import active_site_id


def is_public_visible(row: Media) -> bool:
    return row.status == "published" and not row.is_deleted


def featured_count_excluding_db(db: Session, *, exclude_file_key: str | None = None) -> int:
    stmt = select(func.count(Media.id)).where(
        Media.site_id == active_site_id(db),
        Media.status == "published",
        Media.is_featured.is_(True),
        Media.is_deleted.is_(False),
    )

    if exclude_file_key:
        stmt = stmt.where(Media.file_key != exclude_file_key)

    return int(db.execute(stmt).scalar_one() or 0)


def enforce_featured_limit_db(
    db: Session,
    *,
    making_featured: bool,
    exclude_file_key: str | None = None,
) -> None:
    if not making_featured:
        return

    if featured_count_excluding_db(db, exclude_file_key=exclude_file_key) >= MAX_FEATURED_MEDIA:
        raise HTTPException(
            400,
            f"Max {MAX_FEATURED_MEDIA} featured media reached. Unfeature another media first.",
        )