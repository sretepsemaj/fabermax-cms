from __future__ import annotations

from typing import Any

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Asset

from ._pagination import safe_limit, safe_offset
from ._paths import normalize_file_key
from ._policies import is_public_visible
from ._serializers import row_to_asset_item


def list_admin_assets_db(db: Session) -> list[dict[str, Any]]:
    rows = list(
        db.execute(
            select(Asset)
            .where(Asset.is_deleted.is_(False))
            .order_by(Asset.id.desc())
        )
        .scalars()
        .all()
    )

    return [row_to_asset_item(row) for row in rows]


def get_admin_asset_db(db: Session, file_key: str) -> dict[str, Any]:
    key = normalize_file_key(file_key)

    row = db.execute(
        select(Asset).where(Asset.file_key == key)
    ).scalar_one_or_none()

    if row is None or row.is_deleted:
        raise HTTPException(404, "Asset not found")

    return row_to_asset_item(row)


def list_public_assets_db(
    db: Session,
    *,
    limit: int = 24,
    offset: int = 0,
) -> list[dict[str, Any]]:
    normalized_limit = safe_limit(limit)
    normalized_offset = safe_offset(offset)

    rows = list(
        db.execute(
            select(Asset)
            .where(
                Asset.is_deleted.is_(False),
                Asset.status == "published",
            )
            .order_by(Asset.id.desc())
            .limit(normalized_limit)
            .offset(normalized_offset)
        )
        .scalars()
        .all()
    )

    return [row_to_asset_item(row) for row in rows]


def get_public_asset_db(db: Session, file_key: str) -> dict[str, Any]:
    key = normalize_file_key(file_key)

    row = db.execute(
        select(Asset).where(Asset.file_key == key)
    ).scalar_one_or_none()

    if row is None or not is_public_visible(row):
        raise HTTPException(404, "Asset not found")

    return row_to_asset_item(row)


def list_public_featured_assets_db(
    db: Session,
    *,
    limit: int = 12,
) -> list[dict[str, Any]]:
    normalized_limit = safe_limit(limit, default=12, maximum=50)

    rows = list(
        db.execute(
            select(Asset)
            .where(
                Asset.is_deleted.is_(False),
                Asset.status == "published",
                Asset.is_featured.is_(True),
            )
            .order_by(Asset.id.desc())
            .limit(normalized_limit)
        )
        .scalars()
        .all()
    )

    return [row_to_asset_item(row) for row in rows]
