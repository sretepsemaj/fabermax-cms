from __future__ import annotations

from typing import Any

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Asset

from ._policies import is_public_visible
from ._serializers import row_to_asset_item


def _normalize_file_key(file_key: str) -> str:
    key = str(file_key or "").strip()

    if "/" in key or "\\" in key:
        raise HTTPException(400, "Invalid file key")

    if key.endswith(".json") or key.endswith(".webp"):
        key = key.rsplit(".", 1)[0]

    return key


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


def list_assets_db(
    db: Session,
    *,
    limit: int = 24,
    offset: int = 0,
) -> list[dict[str, Any]]:
    safe_limit = _safe_limit(limit)
    safe_offset = _safe_offset(offset)

    rows = list(
        db.execute(
            select(Asset)
            .where(Asset.is_deleted.is_(False))
            .order_by(Asset.id.desc())
            .limit(safe_limit)
            .offset(safe_offset)
        )
        .scalars()
        .all()
    )

    return [row_to_asset_item(row) for row in rows]


def get_asset_db(db: Session, file_key: str) -> dict[str, Any]:
    key = _normalize_file_key(file_key)

    row = db.execute(
        select(Asset).where(Asset.file_key == key)
    ).scalar_one_or_none()

    if row is None or row.is_deleted:
        raise HTTPException(404, "Asset not found")

    return row_to_asset_item(row)


def list_public_assets_db(db: Session) -> list[dict[str, Any]]:
    rows = list(
        db.execute(
            select(Asset)
            .where(Asset.is_deleted.is_(False))
            .order_by(Asset.id.desc())
        )
        .scalars()
        .all()
    )

    return [row_to_asset_item(row) for row in rows if is_public_visible(row)]


def list_public_featured_assets_db(
    db: Session,
    *,
    limit: int = 12,
) -> list[dict[str, Any]]:
    safe_limit = _safe_limit(limit, default=12, maximum=50)

    rows = list(
        db.execute(
            select(Asset)
            .where(
                Asset.is_deleted.is_(False),
                Asset.status == "published",
                Asset.is_featured.is_(True),
            )
            .order_by(Asset.id.desc())
            .limit(safe_limit)
        )
        .scalars()
        .all()
    )

    return [row_to_asset_item(row) for row in rows]
