from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Media
from app.services.media._strings import slugify
from app.services.sites.context import active_site_id

# Address allocation only: reads and unrelated saves never rewrite legacy slugs.
RESERVED_GALLERY_SLUGS = frozenset({"all"})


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

    `collection` and `category` are stored slugs or None; None and "" are
    the same place. Pass `exclude_id` when renaming an existing item, so its
    own slug does not count as taken. A deleted item's slug is free again:
    its files are gone, and a piece uploaded again keeps its old address.
    """
    base = slugify(desired or "media")
    candidate = base
    n = 2

    while True:
        query = select(Media.id).where(
            Media.site_id == active_site_id(db),
            func.lower(func.coalesce(Media.collection, "")) == (collection or "").lower(),
            func.lower(func.coalesce(Media.category, "")) == (category or "").lower(),
            Media.slug == candidate,
            Media.is_deleted.is_(False),
        )
        if exclude_id is not None:
            query = query.where(Media.id != exclude_id)
        existing = db.execute(query.limit(1)).scalar_one_or_none()

        reserved = bool(collection and category) and candidate in RESERVED_GALLERY_SLUGS
        if existing is None and not reserved:
            return candidate

        candidate = f"{base}-{n}"
        n += 1
