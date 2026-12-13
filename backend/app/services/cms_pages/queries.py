from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage
from app.services.cms_pages._serializers import serialize_page_row
from app.services.sites.context import active_site_id
from app.utils.paths import normalize_page_path


def list_admin_pages_db(db: Session) -> list[dict[str, Any]]:
    pages = (
        db.execute(
            select(CmsPage)
            .where(CmsPage.site_id == active_site_id(db))
            .order_by(CmsPage.nav_order.asc().nulls_first(), CmsPage.path.asc())
        )
        .scalars()
        .all()
    )

    return [{**serialize_page_row(page), "seo_unchecked": page.seo_unchecked} for page in pages]


def get_admin_page_by_id_db(db: Session, page_id: int) -> CmsPage | None:
    return db.execute(
        select(CmsPage).where(CmsPage.id == page_id, CmsPage.site_id == active_site_id(db))
    ).scalar_one_or_none()


def list_public_pages_db(db: Session) -> list[dict[str, Any]]:
    pages = (
        db.execute(
            select(CmsPage)
            .where(CmsPage.site_id == active_site_id(db), CmsPage.published.is_(True))
            .order_by(CmsPage.nav_order.asc().nulls_first(), CmsPage.path.asc())
        )
        .scalars()
        .all()
    )

    return [serialize_page_row(page) for page in pages]


def get_public_page_by_path_db(db: Session, path: str) -> dict[str, Any] | None:
    normalized_path = normalize_page_path(path)

    page = (
        db.execute(
            select(CmsPage).where(
                CmsPage.site_id == active_site_id(db),
                CmsPage.path == normalized_path,
                CmsPage.published.is_(True),
            )
        )
        .scalars()
        .first()
    )

    if page is None:
        return None

    return serialize_page_row(page)


