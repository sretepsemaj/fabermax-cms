from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.header_nav import HeaderNavRead
from app.services.header_nav.queries import get_header_nav

router = APIRouter()


@router.get("", response_model=ApiResponse[HeaderNavRead], name="public.header_nav:get")
def get_public_header_nav(
    db: Session = Depends(get_db),
) -> ApiResponse[HeaderNavRead]:
    header_nav = get_header_nav(db)

    return ApiResponse(
        ok=True,
        data=header_nav,
        meta=ApiMeta(resource="public.header_nav", action="get"),
        error=None,
    )
