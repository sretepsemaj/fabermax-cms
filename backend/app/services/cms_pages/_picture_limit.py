"""Picture First write policy; counting itself has no site dependencies."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage, SiteConfig
from app.services.cms_pages._picture_sections import count_picture_sections
from app.services.cms_pages.errors import CmsPageError
from app.services.sites.context import active_site_id


def check_picture_limit_db(
    db: Session, template: str, content: dict[str, Any] | None, *, page: CmsPage | None = None,
) -> None:
    """Refuse new excess, without preventing repairs to existing over-limit pages."""
    site_id = active_site_id(db)
    if page is not None and page.site_id != site_id:
        raise CmsPageError(code="ADMIN_PAGE_NOT_FOUND", message="Page not found", status_code=404)
    if template not in {"content", "contact"}:
        return
    config = db.scalar(select(SiteConfig).where(SiteConfig.site_id == site_id))
    if config is None or (config.identity_json or {}).get("page_design") != "picture_first":
        return
    count = count_picture_sections(content)
    previous = count_picture_sections(page.content_json) if page is not None else 0
    if count > max(4, previous):
        raise CmsPageError(
            code="ADMIN_PAGE_PICTURE_LIMIT", status_code=422,
            message=f"A page can have at most four picture sections; this page has {count}.",
        )
