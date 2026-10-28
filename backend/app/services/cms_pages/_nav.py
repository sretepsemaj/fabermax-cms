"""Where a page sits in the menu: at the top, or under one other page.

The menu is one level deep (Jewelry ▸ Earrings), so a parent must itself be
at the top, and a page with pages under it cannot move under another.
"""
from __future__ import annotations

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models import CmsPage
from app.services.cms_pages.errors import (
    nav_parent_self,
    nav_parent_unknown,
    nav_too_deep,
)
from app.services.sites.context import active_site_id


def validate_nav_parent_db(db: Session, parent_id: int | None, *, page_id: int | None = None) -> int | None:
    """The parent to store, after checking it fits the menu's rules."""
    if parent_id is None:
        return None
    if parent_id == page_id:
        raise nav_parent_self()
    parent = db.execute(
        select(CmsPage).where(CmsPage.site_id == active_site_id(db), CmsPage.id == parent_id)
    ).scalar_one_or_none()
    if parent is None:
        raise nav_parent_unknown()
    if parent.nav_parent_id is not None:
        raise nav_too_deep()
    if page_id is not None and has_nav_children_db(db, page_id):
        raise nav_too_deep()
    return parent_id


def has_nav_children_db(db: Session, page_id: int) -> bool:
    return db.execute(
        select(CmsPage.id).where(CmsPage.site_id == active_site_id(db), CmsPage.nav_parent_id == page_id)
    ).first() is not None


def release_nav_children_db(db: Session, page_id: int) -> None:
    """Move the pages under `page_id` back to the top of the menu, before it is deleted."""
    db.execute(
        update(CmsPage)
        .where(CmsPage.site_id == active_site_id(db), CmsPage.nav_parent_id == page_id)
        .values(nav_parent_id=None)
    )
