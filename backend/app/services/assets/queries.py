from __future__ import annotations

from typing import Any

from fastapi import HTTPException
from sqlalchemy import ColumnElement, func, select
from sqlalchemy.orm import Session

from app.models import Asset

from ._pagination import safe_limit, safe_offset
from ._paths import normalize_file_key
from ._policies import is_public_visible
from ._serializers import row_to_asset_item


def _asset_label(value: str) -> str:
    return str(value or "").replace("-", " ").replace("_", " ").title()


def list_admin_assets_db(
    db: Session,
    *,
    asset_role: str | None = None,
) -> list[dict[str, Any]]:
    filters: list[ColumnElement[bool]] = [Asset.is_deleted.is_(False)]

    if asset_role:
        filters.append(Asset.asset_role == str(asset_role).strip().lower())

    rows = list(
        db.execute(
            select(Asset)
            .where(*filters)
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


def get_admin_asset_labels_db(
    db: Session,
    *,
    asset_role: str | None = None,
) -> dict[str, list[dict[str, Any]]]:
    filters: list[ColumnElement[bool]] = [Asset.is_deleted.is_(False)]

    if asset_role:
        filters.append(Asset.asset_role == str(asset_role).strip().lower())

    role_rows = db.execute(
        select(Asset.asset_role, func.count(Asset.id))
        .where(Asset.is_deleted.is_(False), Asset.asset_role != "")
        .group_by(Asset.asset_role)
        .order_by(Asset.asset_role.asc())
    ).all()

    collection_rows = db.execute(
        select(Asset.collection, func.count(Asset.id))
        .where(*filters, Asset.collection.is_not(None), Asset.collection != "")
        .group_by(Asset.collection)
        .order_by(Asset.collection.asc())
    ).all()

    category_rows = db.execute(
        select(Asset.collection, Asset.category, func.count(Asset.id))
        .where(*filters, Asset.category.is_not(None), Asset.category != "")
        .group_by(Asset.collection, Asset.category)
        .order_by(Asset.collection.asc(), Asset.category.asc())
    ).all()

    return {
        "roles": [
            {
                "value": str(role),
                "label": _asset_label(str(role)),
                "count": int(count or 0),
                "collection": None,
            }
            for role, count in role_rows
        ],
        "collections": [
            {
                "value": str(collection),
                "label": _asset_label(str(collection)),
                "count": int(count or 0),
                "collection": None,
            }
            for collection, count in collection_rows
        ],
        "categories": [
            {
                "value": str(category),
                "label": _asset_label(str(category)),
                "count": int(count or 0),
                "collection": str(collection) if collection else None,
            }
            for collection, category, count in category_rows
        ],
    }


def list_public_assets_db(
    db: Session,
    *,
    limit: int = 24,
    offset: int = 0,
    asset_role: str | None = None,
    collection: str | None = None,
    category: str | None = None,
    featured: bool | None = None,
    sort: str = "sort_order",
) -> list[dict[str, Any]]:
    normalized_limit = safe_limit(limit)
    normalized_offset = safe_offset(offset)
    normalized_sort = str(sort or "sort_order").strip().lower()

    filters: list[ColumnElement[bool]] = [
        Asset.is_deleted.is_(False),
        Asset.status == "published",
    ]

    if asset_role:
        filters.append(Asset.asset_role == str(asset_role).strip().lower())

    if collection:
        filters.append(Asset.collection == str(collection).strip().lower())

    if category:
        filters.append(Asset.category == str(category).strip().lower())

    if featured is not None:
        filters.append(Asset.is_featured.is_(bool(featured)))

    if normalized_sort == "newest":
        order_by = (Asset.id.desc(),)
    elif normalized_sort == "title":
        order_by = (Asset.title.asc(), Asset.id.desc())
    else:
        order_by = (Asset.sort_order.asc(), Asset.id.desc())

    rows = list(
        db.execute(
            select(Asset)
            .where(*filters)
            .order_by(*order_by)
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


def get_public_asset_labels_db(
    db: Session,
    *,
    asset_role: str = "inventory_image",
) -> dict[str, list[dict[str, Any]]]:
    normalized_role = str(asset_role or "inventory_image").strip().lower()
    base_filters: list[ColumnElement[bool]] = [
        Asset.is_deleted.is_(False),
        Asset.status == "published",
        Asset.asset_role == normalized_role,
    ]

    collection_rows = db.execute(
        select(Asset.collection, func.count(Asset.id))
        .where(*base_filters, Asset.collection.is_not(None), Asset.collection != "")
        .group_by(Asset.collection)
        .order_by(Asset.collection.asc())
    ).all()

    category_rows = db.execute(
        select(Asset.collection, Asset.category, func.count(Asset.id))
        .where(*base_filters, Asset.category.is_not(None), Asset.category != "")
        .group_by(Asset.collection, Asset.category)
        .order_by(Asset.collection.asc(), Asset.category.asc())
    ).all()

    role_count = int(
        db.execute(select(func.count(Asset.id)).where(*base_filters)).scalar_one() or 0
    )

    return {
        "roles": [
            {
                "value": normalized_role,
                "label": _asset_label(normalized_role),
                "count": role_count,
                "collection": None,
            }
        ],
        "collections": [
            {
                "value": str(collection),
                "label": _asset_label(str(collection)),
                "count": int(count or 0),
                "collection": None,
            }
            for collection, count in collection_rows
        ],
        "categories": [
            {
                "value": str(category),
                "label": _asset_label(str(category)),
                "count": int(count or 0),
                "collection": str(collection) if collection else None,
            }
            for collection, category, count in category_rows
        ],
    }
