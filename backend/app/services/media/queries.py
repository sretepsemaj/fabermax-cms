from __future__ import annotations

from typing import Any

from fastapi import HTTPException
from sqlalchemy import ColumnElement, func, select
from sqlalchemy.orm import Session

from app.models import Media
from app.schemas.media_vocabulary import MediaPublicSort
from app.services.sites.context import active_site_id

from ._pagination import safe_limit, safe_offset
from ._paths import normalize_file_key
from ._serializers import row_to_media_public_read, row_to_media_read


def _media_label(value: str) -> str:
    return str(value or "").replace("-", " ").replace("_", " ").title()


def list_admin_media_db(
    db: Session,
    *,
    media_role: str | None = None,
) -> list[dict[str, Any]]:
    filters: list[ColumnElement[bool]] = [Media.site_id == active_site_id(db), Media.is_deleted.is_(False)]

    if media_role:
        filters.append(Media.media_role == str(media_role).strip().lower())

    rows = list(
        db.execute(
            select(Media)
            .where(*filters)
            .order_by(Media.id.desc())
        )
        .scalars()
        .all()
    )

    return [row_to_media_read(row) for row in rows]


def get_admin_media_db(db: Session, file_key: str) -> dict[str, Any]:
    key = normalize_file_key(file_key)

    row = db.execute(
        select(Media).where(Media.site_id == active_site_id(db), Media.file_key == key)
    ).scalar_one_or_none()

    if row is None or row.is_deleted:
        raise HTTPException(404, "Media not found")

    return row_to_media_read(row)


def find_admin_media_by_path_db(db: Session, file_path: str) -> dict[str, Any] | None:
    """The site's image at this address (as section images store it), or None."""
    row = db.execute(
        select(Media).where(
            Media.site_id == active_site_id(db), Media.file_path == file_path.strip(), Media.is_deleted.is_(False)
        )
    ).scalars().first()
    return row_to_media_read(row) if row is not None else None


def get_admin_media_labels_db(
    db: Session,
    *,
    media_role: str | None = None,
) -> dict[str, list[dict[str, Any]]]:
    filters: list[ColumnElement[bool]] = [Media.site_id == active_site_id(db), Media.is_deleted.is_(False)]

    if media_role:
        filters.append(Media.media_role == str(media_role).strip().lower())

    role_rows = db.execute(
        select(Media.media_role, func.count(Media.id))
        .where(Media.site_id == active_site_id(db), Media.is_deleted.is_(False), Media.media_role != "")
        .group_by(Media.media_role)
        .order_by(Media.media_role.asc())
    ).all()

    collection_rows = db.execute(
        select(Media.collection, func.count(Media.id))
        .where(*filters, Media.collection.is_not(None), Media.collection != "")
        .group_by(Media.collection)
        .order_by(Media.collection.asc().nulls_first())
    ).all()

    category_rows = db.execute(
        select(Media.collection, Media.category, func.count(Media.id))
        .where(*filters, Media.category.is_not(None), Media.category != "")
        .group_by(Media.collection, Media.category)
        .order_by(Media.collection.asc().nulls_first(), Media.category.asc().nulls_first())
    ).all()

    return {
        "roles": [
            {
                "value": str(role),
                "label": _media_label(str(role)),
                "count": int(count or 0),
                "collection": None,
            }
            for role, count in role_rows
        ],
        "collections": [
            {
                "value": str(collection),
                "label": _media_label(str(collection)),
                "count": int(count or 0),
                "collection": None,
            }
            for collection, count in collection_rows
        ],
        "categories": [
            {
                "value": str(category),
                "label": _media_label(str(category)),
                "count": int(count or 0),
                "collection": str(collection) if collection else None,
            }
            for collection, category, count in category_rows
        ],
    }


def list_public_media_db(
    db: Session,
    *,
    limit: int = 24,
    offset: int = 0,
    media_role: str | None = None,
    collection: str | None = None,
    category: str | None = None,
    featured: bool | None = None,
    sort: MediaPublicSort = "sort_order",
) -> list[dict[str, Any]]:
    normalized_limit = safe_limit(limit)
    normalized_offset = safe_offset(offset)

    filters: list[ColumnElement[bool]] = [
        Media.site_id == active_site_id(db),
        Media.is_deleted.is_(False),
        Media.status == "published",
    ]

    if media_role:
        filters.append(Media.media_role == str(media_role).strip().lower())

    if collection:
        filters.append(Media.collection == str(collection).strip().lower())

    if category:
        filters.append(Media.category == str(category).strip().lower())

    if featured is not None:
        filters.append(Media.is_featured.is_(bool(featured)))

    if sort == "newest":
        order_by = (Media.id.desc(),)
    elif sort == "title":
        order_by = (Media.title.asc(), Media.id.desc())
    else:
        order_by = (Media.sort_order.asc(), Media.id.desc())

    rows = list(
        db.execute(
            select(Media)
            .where(*filters)
            .order_by(*order_by)
            .limit(normalized_limit)
            .offset(normalized_offset)
        )
        .scalars()
        .all()
    )

    return [row_to_media_public_read(row) for row in rows]


def list_public_featured_media_db(
    db: Session,
    *,
    limit: int = 12,
) -> list[dict[str, Any]]:
    normalized_limit = safe_limit(limit, default=12, maximum=50)

    rows = list(
        db.execute(
            select(Media)
            .where(
                Media.site_id == active_site_id(db),
                Media.is_deleted.is_(False),
                Media.status == "published",
                Media.is_featured.is_(True),
            )
            .order_by(Media.id.desc())
            .limit(normalized_limit)
        )
        .scalars()
        .all()
    )

    return [row_to_media_public_read(row) for row in rows]


def get_public_media_labels_db(
    db: Session,
    *,
    media_role: str = "media_image",
) -> dict[str, list[dict[str, Any]]]:
    normalized_role = str(media_role or "media_image").strip().lower()
    base_filters: list[ColumnElement[bool]] = [
        Media.site_id == active_site_id(db),
        Media.is_deleted.is_(False),
        Media.status == "published",
        Media.media_role == normalized_role,
    ]

    collection_rows = db.execute(
        select(Media.collection, func.count(Media.id))
        .where(*base_filters, Media.collection.is_not(None), Media.collection != "")
        .group_by(Media.collection)
        .order_by(Media.collection.asc().nulls_first())
    ).all()

    category_rows = db.execute(
        select(Media.collection, Media.category, func.count(Media.id))
        .where(*base_filters, Media.category.is_not(None), Media.category != "")
        .group_by(Media.collection, Media.category)
        .order_by(Media.collection.asc().nulls_first(), Media.category.asc().nulls_first())
    ).all()

    role_count = int(
        db.execute(select(func.count(Media.id)).where(*base_filters)).scalar_one() or 0
    )

    return {
        "roles": [
            {
                "value": normalized_role,
                "label": _media_label(normalized_role),
                "count": role_count,
                "collection": None,
            }
        ],
        "collections": [
            {
                "value": str(collection),
                "label": _media_label(str(collection)),
                "count": int(count or 0),
                "collection": None,
            }
            for collection, count in collection_rows
        ],
        "categories": [
            {
                "value": str(category),
                "label": _media_label(str(category)),
                "count": int(count or 0),
                "collection": str(collection) if collection else None,
            }
            for collection, category, count in category_rows
        ],
    }
