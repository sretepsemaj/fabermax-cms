from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage
from app.services.cms_pages.errors import path_exists, path_reserved, root_reserved
from app.services.sites.context import active_site_id
from app.utils.paths import normalize_page_path

RESERVED_PATHS = {
    "/media",
}

RESERVED_PATH_PREFIXES = {
    "/admin",
    "/api",
    "/login",
    "/signup",
}


def validate_page_path_db(
    db: Session,
    path: str,
    *,
    template: str | None = None,
    exclude_page_id: int | None = None,
) -> str:
    normalized_path = normalize_page_path(path)
    normalized_template = str(template or "").strip().lower()

    if normalized_path == "/" and normalized_template != "home":
        raise root_reserved()

    if normalized_path in RESERVED_PATHS:
        raise path_reserved(f"The {normalized_path} route is reserved")

    if any(
        normalized_path == prefix or normalized_path.startswith(f"{prefix}/")
        for prefix in RESERVED_PATH_PREFIXES
    ):
        raise path_reserved("The admin, API, login and signup addresses are reserved")

    existing_page = db.execute(
        select(CmsPage).where(CmsPage.site_id == active_site_id(db), CmsPage.path == normalized_path)
    ).scalar_one_or_none()

    if existing_page is not None and existing_page.id != exclude_page_id:
        raise path_exists()

    return normalized_path
