from __future__ import annotations

from app.services.errors import DomainError


class MenuError(DomainError):
    """A menu change that cannot be made."""


def menu_page_unknown() -> MenuError:
    return MenuError(code="ADMIN_MENU_PAGE_UNKNOWN", message="That page is not a page of this site", status_code=404)


def menu_home() -> MenuError:
    return MenuError(
        code="ADMIN_MENU_HOME",
        message="Home is not in the menu: the site's name and logo already link to it",
        status_code=422,
    )


def menu_group_in_group() -> MenuError:
    return MenuError(
        code="ADMIN_MENU_TOO_DEEP",
        message="The menu is one level deep: a page with pages under it cannot go into a group",
        status_code=422,
    )


def menu_not_a_group() -> MenuError:
    return MenuError(code="ADMIN_MENU_NOT_A_GROUP", message="No pages sit under that page in the menu", status_code=422)


def menu_nothing_to_undo() -> MenuError:
    return MenuError(code="ADMIN_MENU_NOTHING_TO_UNDO", message="There is no menu change to undo", status_code=409)


def menu_parent_hidden() -> MenuError:
    return MenuError(
        code="ADMIN_MENU_PARENT_HIDDEN",
        message="That page is not in the menu: show it first, then put pages under it",
        status_code=422,
    )
