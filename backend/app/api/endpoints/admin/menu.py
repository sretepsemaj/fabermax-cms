from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.api_response import ApiAction, ApiMeta, ApiResponse
from app.schemas.menu import (
    MenuData,
    MenuGroupRequest,
    MenuMoveRequest,
    MenuParentRequest,
    MenuRead,
    MenuRenameRequest,
    MenuUngroupRequest,
    MenuVisibilityRequest,
)
from app.services.menu.operations import (
    group_pages,
    move_page,
    rename_menu_item,
    set_page_parent,
    set_page_visibility,
    undo_menu_change,
    ungroup_pages,
)
from app.services.menu.queries import get_menu_db

router = APIRouter()

RESOURCE = "admin.menu"


def _menu_response(menu: MenuRead, action: ApiAction) -> ApiResponse[MenuData]:
    return ApiResponse(ok=True, data=MenuData(menu=menu), meta=ApiMeta(resource=RESOURCE, action=action), error=None)


@router.get("", response_model=ApiResponse[MenuData], summary="Get the site's menu", name="admin.menu:get")
def get_menu(_: None = Depends(require_admin), db: Session = Depends(get_db)) -> ApiResponse[MenuData]:
    return _menu_response(get_menu_db(db), "get")


@router.post("/group", response_model=ApiResponse[MenuData], summary="Put pages under one menu item", name="admin.menu:create")
def post_group(
    payload: MenuGroupRequest, _: None = Depends(require_admin), db: Session = Depends(get_db)
) -> ApiResponse[MenuData]:
    return _menu_response(group_pages(db, payload.page_ids, payload.label), "create")


@router.post("/ungroup", response_model=ApiResponse[MenuData], summary="Move a group's pages back to the top", name="admin.menu:update")
def post_ungroup(
    payload: MenuUngroupRequest, _: None = Depends(require_admin), db: Session = Depends(get_db)
) -> ApiResponse[MenuData]:
    return _menu_response(ungroup_pages(db, payload.page_id, hide_group_page=payload.hide_group_page), "update")


@router.post("/move", response_model=ApiResponse[MenuData], summary="Move a page up or down", name="admin.menu:update")
def post_move(
    payload: MenuMoveRequest, _: None = Depends(require_admin), db: Session = Depends(get_db)
) -> ApiResponse[MenuData]:
    return _menu_response(move_page(db, payload.page_id, payload.direction), "update")


@router.post("/parent", response_model=ApiResponse[MenuData], summary="Move a page into or out of a group", name="admin.menu:update")
def post_parent(
    payload: MenuParentRequest, _: None = Depends(require_admin), db: Session = Depends(get_db)
) -> ApiResponse[MenuData]:
    return _menu_response(set_page_parent(db, payload.page_id, payload.parent_id), "update")


@router.post("/visibility", response_model=ApiResponse[MenuData], summary="Show or hide a page in the menu", name="admin.menu:update")
def post_visibility(
    payload: MenuVisibilityRequest, _: None = Depends(require_admin), db: Session = Depends(get_db)
) -> ApiResponse[MenuData]:
    return _menu_response(set_page_visibility(db, payload.page_id, payload.in_menu), "update")


@router.post("/rename", response_model=ApiResponse[MenuData], summary="Change what the menu says", name="admin.menu:update")
def post_rename(
    payload: MenuRenameRequest, _: None = Depends(require_admin), db: Session = Depends(get_db)
) -> ApiResponse[MenuData]:
    return _menu_response(rename_menu_item(db, payload.page_id, payload.label), "update")


@router.post("/undo", response_model=ApiResponse[MenuData], summary="Undo the last menu change", name="admin.menu:update")
def post_undo(_: None = Depends(require_admin), db: Session = Depends(get_db)) -> ApiResponse[MenuData]:
    return _menu_response(undo_menu_change(db), "update")
