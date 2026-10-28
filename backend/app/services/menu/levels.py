"""The menu's two levels, read from the pages and written back in order.

A page is in the menu when it shows in it and is not Home. It sits under
its parent when that parent is in the menu too; otherwise at the top, which
is how the public header draws it.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage
from app.services.sites.context import active_site_id

HOME_TEMPLATE = "home"


@dataclass
class MenuLevels:
    top: list[CmsPage] = field(default_factory=list)
    children: dict[int, list[CmsPage]] = field(default_factory=dict)

    def under(self, page: CmsPage) -> list[CmsPage]:
        return self.children.get(page.id, [])

    def level_of(self, page: CmsPage) -> list[CmsPage]:
        """The list the page sits in: the top, or its parent's pages."""
        for pages in self.children.values():
            if page in pages:
                return pages
        return self.top


def site_pages_db(db: Session) -> list[CmsPage]:
    return list(db.execute(select(CmsPage).where(CmsPage.site_id == active_site_id(db))).scalars())


def in_menu(page: CmsPage) -> bool:
    return page.show_in_nav and page.template != HOME_TEMPLATE


def _menu_order(page: CmsPage) -> tuple[bool, int, str]:
    return (page.nav_order is None, page.nav_order or 0, page.path)


def read_levels(pages: list[CmsPage]) -> MenuLevels:
    menu = sorted((page for page in pages if in_menu(page)), key=_menu_order)
    parents = {page.id for page in menu if page.nav_parent_id is None}
    levels = MenuLevels()
    for page in menu:
        parent_id = page.nav_parent_id
        if parent_id is not None and parent_id in parents:
            levels.children.setdefault(parent_id, []).append(page)
        else:
            levels.top.append(page)
    return levels


def write_levels(levels: MenuLevels) -> None:
    """Number every level 1, 2, 3... and set each page's parent to match."""
    for index, page in enumerate(levels.top, start=1):
        page.show_in_nav = True
        page.nav_parent_id = None
        page.nav_order = index
    for parent_id, pages in levels.children.items():
        for index, page in enumerate(pages, start=1):
            page.show_in_nav = True
            page.nav_parent_id = parent_id
            page.nav_order = index
