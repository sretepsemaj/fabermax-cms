from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import CmsPage
from app.schemas.menu import MenuItem, MenuRead
from app.services.menu.history import last_change
from app.services.menu.levels import HOME_TEMPLATE, in_menu, read_levels, site_pages_db


def _item(page: CmsPage, children: list[MenuItem] | None = None) -> MenuItem:
    return MenuItem(
        page_id=page.id,
        label=page.nav_label or page.title or page.path,
        path=page.path,
        template=page.template,
        published=page.published,
        children=children or [],
    )


def get_menu_db(db: Session) -> MenuRead:
    """The active site's menu as a tree, then its pages that are not in the menu (Home aside)."""
    pages = site_pages_db(db)
    levels = read_levels(pages)
    hidden = sorted(
        (page for page in pages if not in_menu(page) and page.template != HOME_TEMPLATE),
        key=lambda page: (page.title or page.path).lower(),
    )
    change = last_change(db)
    return MenuRead(
        items=[_item(page, [_item(child) for child in levels.under(page)]) for page in levels.top],
        hidden=[_item(page) for page in hidden],
        can_undo=change is not None,
        last_change=change.kind if change else None,
    )
