from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Asset
from app.services.assets._strings import slugify


def normalize_file_key(file_key: str) -> str:
    key = str(file_key or "").strip()

    if key.endswith(".json") or key.endswith(".webp"):
        key = key.rsplit(".", 1)[0]

    if "/" in key or "\\" in key:
        raise HTTPException(400, "Invalid file key")

    return key


def ensure_unique_slug_db(
    db: Session,
    collection: str | None,
    category: str | None,
    desired: str,
) -> str:
    base = slugify(desired or "asset")
    candidate = base
    n = 2

    normalized_collection = slugify(collection or "general")
    normalized_category = slugify(category or "general")

    while True:
        existing = db.execute(
            select(Asset.id)
            .where(
                func.lower(func.coalesce(Asset.collection, ""))
                == normalized_collection,
                func.lower(func.coalesce(Asset.category, "")) == normalized_category,
                Asset.slug == candidate,
            )
            .limit(1)
        ).scalar_one_or_none()

        if existing is None:
            return candidate

        candidate = f"{base}-{n}"
        n += 1
