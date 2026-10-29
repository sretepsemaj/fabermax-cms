"""Adding one section to the end of a page, through the same checks as a save in the admin."""
from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage
from app.schemas.cms_pages import CmsPageUpdate
from app.services.cms_pages.commands import update_admin_page_db
from app.services.cms_pages.errors import page_not_found
from app.services.sites.context import active_site_id
from app.utils.paths import normalize_page_path


def add_page_section_db(db: Session, path: str, section: dict[str, Any], *, may_edit_layouts: bool) -> dict[str, Any]:
    normalized = normalize_page_path(path)
    page = db.execute(
        select(CmsPage).where(CmsPage.site_id == active_site_id(db), CmsPage.path == normalized)
    ).scalar_one_or_none()
    if page is None:
        raise page_not_found(normalized)
    content = dict(page.content_json or {})
    content["sections"] = [*(content.get("sections") or []), section]
    return update_admin_page_db(db, page, CmsPageUpdate(content=content), may_edit_layouts=may_edit_layouts)
