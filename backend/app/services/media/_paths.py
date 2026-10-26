from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Media
from app.services.media._strings import slugify


def normalize_file_key(file_key: str) -> str:
    key = str(file_key or "").strip()

    if key.endswith((".json", ".webp")):
        key = key.rsplit(".", 1)[0]

    if "/" in key or "\\" in key:
        raise HTTPException(400, "Invalid file key")

    return key


def ensure_unique_slug_db(
    db: Session,
    collection: str | None,
    category: str | None,
    desired: str,
    *,
    exclude_id: int | None = None,
) -> str:
    """First free slug for `desired` within the collection and category.

    Pass `exclude_id` when renaming an existing item, so its own slug does not
    count as taken.
    """
    base = slugify(desired or "media")
    candidate = base
    n = 2

    normalized_collection = slugify(collection or "general")
    normalized_category = slugify(category or "general")

    while True:
        query = select(Media.id).where(
            func.lower(func.coalesce(Media.collection, "")) == normalized_collection,
            func.lower(func.coalesce(Media.category, "")) == normalized_category,
            Media.slug == candidate,
        )
        if exclude_id is not None:
            query = query.where(Media.id != exclude_id)
        existing = db.execute(query.limit(1)).scalar_one_or_none()

        if existing is None:
            return candidate

        candidate = f"{base}-{n}"
        n += 1
