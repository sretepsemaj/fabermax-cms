from __future__ import annotations

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import MediaAsset
from app.services.media_assets.images import slugify


def build_canonical_path(section: str, category: str | None, slug: str) -> str:
    s = slugify(section or "photos")
    c = slugify(category or "general")
    return f"/{s}/{c}/{slug}"


def ensure_unique_slug_db(
    db: Session, section: str, category: str | None, desired: str
) -> str:
    from sqlalchemy import select

    base = slugify(desired)
    candidate = base
    n = 2
    sec = slugify(section or "photos")
    cat = slugify(category or "general")

    while True:
        existing = db.execute(
            select(MediaAsset.id)
            .where(
                MediaAsset.section == sec,
                func.lower(func.coalesce(MediaAsset.category, "")) == cat,
                MediaAsset.slug == candidate,
            )
            .limit(1)
        ).scalar_one_or_none()
        if existing is None:
            return candidate
        candidate = f"{base}-{n}"
        n += 1
