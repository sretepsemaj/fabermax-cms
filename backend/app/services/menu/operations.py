"""The changes the Menu card and Orion make to a site's menu.

Each is one step: it reads the menu's two levels, changes them, numbers
them again (1, 2, 3...), records what the menu was before so "Undo" can put
it back, and commits. A rule broken anywhere leaves the menu as it was.
"""
from __future__ import annotations

from collections.abc import Callable

from sqlalchemy.orm import Session

from app.models import CmsPage
from app.schemas.cms_pages import CmsPageCreate
from app.schemas.menu import MenuRead
from app.services.cms_pages._nav import validate_nav_parent_db
from app.services.cms_pages.commands import build_page_row_db
from app.services.menu.errors import (
    menu_group_in_group,
    menu_home,
    menu_not_a_group,
    menu_page_unknown,
    menu_parent_hidden,
)
from app.services.menu.history import record_change, snapshot, undo_last_change
from app.services.menu.levels import (
    HOME_TEMPLATE,
    MenuLevels,
    read_levels,
    site_pages_db,
    write_levels,
)
from app.services.menu.queries import get_menu_db
from app.utils.slug import slugify

# What a new group's page shows before anyone edits it.
_GALLERY_TEMPLATE = "media"


def _change(db: Session, kind: str, apply: Callable[[list[CmsPage], MenuLevels], int | None]) -> MenuRead:
    """Run one menu change: `apply` edits the levels and returns a page it created, if any."""
    pages = site_pages_db(db)
    before = snapshot(pages)
    try:
        levels = read_levels(pages)
        created_page_id = apply(pages, levels)
        write_levels(levels)
        record_change(db, kind, before, created_page_id=created_page_id)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return get_menu_db(db)


def _page(pages: list[CmsPage], page_id: int) -> CmsPage:
    page = next((page for page in pages if page.id == page_id), None)
    if page is None:
        raise menu_page_unknown()
    return page


def _take_out(levels: MenuLevels, page: CmsPage) -> int:
    """Remove the page from whichever level holds it; returns where it was in that level."""
    level = levels.level_of(page)
    if page not in level:
        return len(levels.top)
    index = level.index(page)
    level.remove(page)
    return index


def group_pages(db: Session, page_ids: list[int], label: str, *, group_path: str | None = None) -> MenuRead:
    """Put the pages under one menu item called `label`, in the place of the first of them.

    A top-level page already at the label's address (/jewelry for "Jewelry"),
    or at `group_path` when given, becomes the group; otherwise a page is
    made for it, at a free address: a gallery when every grouped page is
    one, so it shows all their pieces.
    """
    def apply(pages: list[CmsPage], levels: MenuLevels) -> int | None:
        chosen = [_page(pages, page_id) for page_id in dict.fromkeys(page_ids)]
        if any(page.template == HOME_TEMPLATE for page in chosen):
            raise menu_home()
        if any(levels.under(page) for page in chosen):
            raise menu_group_in_group()
        slug = slugify(label, fallback="group")
        existing = next((page for page in pages if page.path == (group_path or f"/{slug}")), None)
        reuse = existing if (
            existing is not None and existing not in chosen
            and existing.template != HOME_TEMPLATE and not _is_child(levels, existing)
        ) else None

        # Where the first chosen page is, or a reused group's own place when
        # the chosen pages are already under it (as when an import is run again).
        places = [levels.top.index(page) for page in chosen if page in levels.top]
        if reuse is not None and reuse in levels.top:
            places.append(levels.top.index(reuse))
        position = min(places, default=len(levels.top))
        position -= sum(1 for page in levels.top[:position] if page is reuse)
        for page in chosen:
            _take_out(levels, page)
        created: CmsPage | None = None
        if reuse is None:
            created = _new_group_page(db, pages, label, slug, chosen)
            group = created
        else:
            group = reuse
            if group in levels.top:
                levels.top.remove(group)
        group.nav_label = label
        levels.top.insert(min(position, len(levels.top)), group)
        levels.children[group.id] = [*levels.under(group), *chosen]
        return created.id if created else None

    return _change(db, "group", apply)


def _is_child(levels: MenuLevels, page: CmsPage) -> bool:
    return any(page in children for children in levels.children.values())


def _new_group_page(db: Session, pages: list[CmsPage], label: str, slug: str, chosen: list[CmsPage]) -> CmsPage:
    taken = {page.path for page in pages}
    path, number = f"/{slug}", 2
    while path in taken:
        path, number = f"/{slug}-{number}", number + 1
    gallery = all(page.template == _GALLERY_TEMPLATE for page in chosen)
    content = (
        {"page_header": {"eyebrow": "", "heading": label, "intro": ""}}
        if gallery else {}
    )
    page = build_page_row_db(db, CmsPageCreate.model_validate({
        "title": label, "path": path, "template": _GALLERY_TEMPLATE if gallery else "content",
        "published": True, "show_in_nav": True, "nav_label": label, "content": content,
    }))
    db.add(page)
    db.flush()
    pages.append(page)
    return page


def ungroup_pages(db: Session, page_id: int, *, hide_group_page: bool = False) -> MenuRead:
    """Move a group's pages back to the top, where the group is; optionally hide the group's page."""
    def apply(pages: list[CmsPage], levels: MenuLevels) -> None:
        group = _page(pages, page_id)
        members = levels.children.pop(group.id, [])
        if not members:
            raise menu_not_a_group()
        position = levels.top.index(group) + 1 if group in levels.top else len(levels.top)
        if hide_group_page:
            position -= 1
            levels.top.remove(group)
            group.show_in_nav = False
        levels.top[position:position] = members

    return _change(db, "ungroup", apply)


def move_page(db: Session, page_id: int, direction: str) -> MenuRead:
    """One place up or down within its level; at either end it stays."""
    def apply(pages: list[CmsPage], levels: MenuLevels) -> None:
        page = _page(pages, page_id)
        level = levels.level_of(page)
        if page not in level:
            raise menu_page_unknown()
        index = level.index(page)
        other = index - 1 if direction == "up" else index + 1
        if 0 <= other < len(level):
            level[index], level[other] = level[other], level[index]

    return _change(db, "move", apply)


def set_page_parent(db: Session, page_id: int, parent_id: int | None) -> MenuRead:
    """Into a group, at its end, or with None out of it to the end of the top level."""
    def apply(pages: list[CmsPage], levels: MenuLevels) -> None:
        page = _page(pages, page_id)
        if parent_id is not None:
            if page.template == HOME_TEMPLATE:
                raise menu_home()
            validate_nav_parent_db(db, parent_id, page_id=page.id)
            parent = _page(pages, parent_id)
            if parent not in levels.top:
                raise menu_parent_hidden()
        _take_out(levels, page)
        if parent_id is None:
            levels.top.append(page)
        else:
            levels.children.setdefault(parent_id, []).append(page)

    return _change(db, "parent", apply)


def set_page_visibility(db: Session, page_id: int, in_menu: bool) -> MenuRead:
    """Hide a page from the menu (its pages move up to the top) or show it again at the end."""
    def apply(pages: list[CmsPage], levels: MenuLevels) -> None:
        page = _page(pages, page_id)
        if in_menu:
            if page not in levels.top and not _is_child(levels, page):
                page.show_in_nav = True
                levels.top.append(page)
            return
        members = levels.children.pop(page.id, [])
        position = _take_out(levels, page)
        if members:
            levels.top[position:position] = members
        page.show_in_nav = False
        page.nav_parent_id = None
        return

    return _change(db, "visibility", apply)


def rename_menu_item(db: Session, page_id: int, label: str) -> MenuRead:
    def apply(pages: list[CmsPage], levels: MenuLevels) -> None:
        _page(pages, page_id).nav_label = label

    return _change(db, "rename", apply)


def undo_menu_change(db: Session) -> MenuRead:
    undo_last_change(db)
    return get_menu_db(db)
