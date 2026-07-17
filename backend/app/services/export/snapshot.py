from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage, Media
from app.services.cms_pages._serializers import serialize_page_row
from app.services.footer.queries import get_footer
from app.services.header_nav.queries import get_header_nav
from app.services.media._serializers import row_to_media_item
from app.services.site_config.queries import get_site_config
from app.services.site_profile.queries import get_site_profile


def _model_to_dict(value: Any) -> dict[str, Any]:
    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json")
    if hasattr(value, "dict"):
        return value.dict()
    if isinstance(value, dict):
        return value
    return dict(value)


def list_export_pages_db(db: Session) -> list[dict[str, Any]]:
    rows = list(
        db.execute(
            select(CmsPage)
            .where(CmsPage.published.is_(True))
            .order_by(CmsPage.nav_order.asc(), CmsPage.path.asc())
        )
        .scalars()
        .all()
    )
    return [serialize_page_row(row) for row in rows]


def list_export_media_db(db: Session) -> list[dict[str, Any]]:
    rows = list(
        db.execute(
            select(Media)
            .where(Media.is_deleted.is_(False), Media.status == "published")
            .order_by(Media.sort_order.asc(), Media.id.desc())
        )
        .scalars()
        .all()
    )
    return [row_to_media_item(row) for row in rows]


def build_export_snapshot_db(db: Session) -> dict[str, Any]:
    return {
        "site_profile": _model_to_dict(get_site_profile(db)),
        "site_config": _model_to_dict(get_site_config(db)),
        "header_nav": get_header_nav(db),
        "footer": get_footer(db),
        "pages": list_export_pages_db(db),
        "media": list_export_media_db(db),
    }
