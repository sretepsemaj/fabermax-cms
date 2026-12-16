"""Recording menu changes, and undoing the last one in a single step."""
from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage, MenuChange
from app.services.menu.errors import menu_nothing_to_undo
from app.services.menu.levels import HOME_TEMPLATE
from app.services.sites.context import active_site_id

# Older changes are dropped; "Undo" only ever takes back the last one today.
_KEEP = 20
_FIELDS = ("show_in_nav", "nav_order", "nav_parent_id", "nav_label")


def snapshot(pages: list[CmsPage]) -> list[dict[str, Any]]:
    """Every page's place in the menu, to put back on undo."""
    return [{"id": page.id, **{name: getattr(page, name) for name in _FIELDS}} for page in pages if page.template != HOME_TEMPLATE]


def record_change(db: Session, kind: str, before: list[dict[str, Any]], *, created_page_id: int | None = None) -> None:
    db.add(MenuChange(site_id=active_site_id(db), kind=kind, before_json=before, created_page_id=created_page_id))
    db.flush()
    stale = db.execute(
        select(MenuChange).where(MenuChange.site_id == active_site_id(db)).order_by(MenuChange.id.desc()).offset(_KEEP)
    ).scalars()
    for change in stale:
        db.delete(change)


def last_change(db: Session) -> MenuChange | None:
    return db.execute(
        select(MenuChange).where(MenuChange.site_id == active_site_id(db)).order_by(MenuChange.id.desc()).limit(1)
    ).scalar_one_or_none()


def undo_last_change(db: Session) -> None:
    """Put every page back where the last change found it, and remove a page it made."""
    change = last_change(db)
    if change is None:
        raise menu_nothing_to_undo()
    pages = {
        page.id: page
        for page in db.execute(select(CmsPage).where(CmsPage.site_id == active_site_id(db))).scalars()
    }
    for state in change.before_json:
        page = pages.get(state["id"])
        if page is not None and page.template != HOME_TEMPLATE:
            for name in _FIELDS:
                setattr(page, name, state[name])
    created = pages.get(change.created_page_id) if change.created_page_id else None
    if created is not None:
        db.flush()
        db.delete(created)
    db.delete(change)
    db.commit()


def clear_history_db(db: Session) -> None:
    """Forget the site's menu changes, once the pages they were about are gone."""
    for change in db.execute(select(MenuChange).where(MenuChange.site_id == active_site_id(db))).scalars():
        db.delete(change)
    db.commit()
