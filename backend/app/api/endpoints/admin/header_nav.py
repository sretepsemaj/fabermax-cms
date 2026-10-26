from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.header_nav import HeaderNavAdminRead, HeaderNavUpdate
from app.services.header_nav.commands import update_header_nav
from app.services.header_nav.queries import get_editable_header_nav

router = APIRouter()


@router.get("", response_model=ApiResponse[HeaderNavAdminRead], name="admin.header_nav:get")
def get_admin_header_nav(
    db: Session = Depends(get_db),
    _: None = Depends(require_admin),
) -> ApiResponse[dict]:
    header_nav = get_editable_header_nav(db)

    return ApiResponse(
        ok=True,
        data=header_nav,
        meta=ApiMeta(resource="admin.header_nav", action="get"),
        error=None,
    )


@router.put("", response_model=ApiResponse[HeaderNavAdminRead], name="admin.header_nav:update")
def put_admin_header_nav(
    payload: HeaderNavUpdate,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin),
) -> ApiResponse[dict]:
    update_header_nav(db, payload)
    header_nav = get_editable_header_nav(db)

    return ApiResponse(
        ok=True,
        data=header_nav,
        meta=ApiMeta(resource="admin.header_nav", action="update"),
        error=None,
    )
