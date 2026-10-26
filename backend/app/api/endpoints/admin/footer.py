from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.footer import FooterRead, FooterReplace
from app.services.footer.commands import replace_footer
from app.services.footer.queries import get_footer

router = APIRouter()


@router.get("", response_model=ApiResponse[FooterRead], name="admin.footer:get")
def get_admin_footer(
    db: Session = Depends(get_db),
    _: None = Depends(require_admin),
) -> ApiResponse[FooterRead]:
    footer = get_footer(db)

    return ApiResponse(
        ok=True,
        data=footer,
        meta=ApiMeta(resource="admin.footer", action="get"),
        error=None,
    )


@router.put("", response_model=ApiResponse[FooterRead], name="admin.footer:update")
def put_admin_footer(
    payload: FooterReplace,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin),
) -> ApiResponse[FooterRead]:
    footer = replace_footer(db, payload)

    return ApiResponse(
        ok=True,
        data=footer,
        meta=ApiMeta(resource="admin.footer", action="update"),
        error=None,
    )
