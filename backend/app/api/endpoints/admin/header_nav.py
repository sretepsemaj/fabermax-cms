from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.header_nav import HeaderNavRead, HeaderNavReplace
from app.services.header_nav.commands import replace_header_nav
from app.services.header_nav.queries import get_header_nav

router = APIRouter()


@router.get("", response_model=ApiResponse[HeaderNavRead], name="admin.header_nav:get")
def get_admin_header_nav(
    db: Session = Depends(get_db),
    _: None = Depends(require_admin),
) -> ApiResponse[HeaderNavRead]:
    header_nav = get_header_nav(db)

    return ApiResponse(
        ok=True,
        data=header_nav,
        meta=ApiMeta(resource="admin.header_nav", action="get"),
        error=None,
    )


@router.put("", response_model=ApiResponse[HeaderNavRead], name="admin.header_nav:update")
def put_admin_header_nav(
    payload: HeaderNavReplace,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin),
) -> ApiResponse[HeaderNavRead]:
    header_nav = replace_header_nav(db, payload)

    return ApiResponse(
        ok=True,
        data=header_nav,
        meta=ApiMeta(resource="admin.header_nav", action="update"),
        error=None,
    )
