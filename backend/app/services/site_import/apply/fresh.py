"""Starting a site over before an import: every page and image goes.

For a site that is still a test, such as a first import being redone with
better rules. It removes the site's pages, its images (soft-deleted, as the
admin does) and its menu history; the site itself, its settings, theme,
style guide, logo and accounts stay. Back up real data first.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage, Media
from app.services.cms_pages.commands import delete_admin_page_db
from app.services.media.commands import delete_admin_media_db
from app.services.menu.history import clear_history_db
from app.services.sites.context import active_site_id

# Images that belong to the site, not to its pages: an import never makes them.
_KEPT_ROLES = ("site_logo",)


@dataclass
class Cleared:
    pages: int
    images: int


def count_site_content_db(db: Session) -> Cleared:
    site_id = active_site_id(db)
    pages = db.execute(select(CmsPage.id).where(CmsPage.site_id == site_id)).scalars().all()
    images = db.execute(select(Media.id).where(*_removable(site_id))).scalars().all()
    return Cleared(pages=len(pages), images=len(images))


def clear_site_content_db(db: Session) -> Cleared:
    cleared = count_site_content_db(db)
    site_id = active_site_id(db)
    for row in db.execute(select(Media).where(*_removable(site_id))).scalars().all():
        delete_admin_media_db(db, row.file_key)
    # Children first, so no page is removed while another still points at it in the menu.
    pages = db.execute(select(CmsPage).where(CmsPage.site_id == site_id)).scalars().all()
    for page in sorted(pages, key=lambda page: page.nav_parent_id is None):
        delete_admin_page_db(db, page)
    clear_history_db(db)
    return cleared


def _removable(site_id: int) -> tuple[Any, ...]:
    return (Media.site_id == site_id, Media.is_deleted.is_(False), Media.media_role.not_in(_KEPT_ROLES))
