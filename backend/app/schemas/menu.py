from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

_REQUEST = ConfigDict(extra="forbid", str_strip_whitespace=True)
MenuLabel = Field(..., min_length=1, max_length=60)


class MenuGroupRequest(BaseModel):
    """Put these pages under one menu item, made for them when it does not exist."""
    model_config = _REQUEST

    page_ids: list[int] = Field(..., min_length=1, max_length=50)
    label: str = MenuLabel


class MenuUngroupRequest(BaseModel):
    """Move a group's pages back to the top of the menu, in its place."""
    model_config = _REQUEST

    page_id: int
    # Also take the group's own page out of the menu; it is never deleted.
    hide_group_page: bool = False


class MenuMoveRequest(BaseModel):
    model_config = _REQUEST

    page_id: int
    direction: Literal["up", "down"]


class MenuParentRequest(BaseModel):
    """Move a page into a group, or with null out of it to the top."""
    model_config = _REQUEST

    page_id: int
    parent_id: int | None


class MenuVisibilityRequest(BaseModel):
    model_config = _REQUEST

    page_id: int
    in_menu: bool


class MenuRenameRequest(BaseModel):
    """What the menu says for a page; the page's own title stays."""
    model_config = _REQUEST

    page_id: int
    label: str = MenuLabel


class MenuItem(BaseModel):
    page_id: int
    label: str
    path: str
    template: str
    published: bool
    children: list[MenuItem] = Field(default_factory=list)


class MenuRead(BaseModel):
    """The menu as the admin shows it: the tree, then the pages left out of it."""
    items: list[MenuItem]
    hidden: list[MenuItem]
    can_undo: bool
    # The kind of change "Undo" would take back, such as "group".
    last_change: str | None = None


class MenuData(BaseModel):
    menu: MenuRead
