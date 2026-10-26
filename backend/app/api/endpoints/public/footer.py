from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.footer import FooterRead
from app.services.footer.queries import get_footer

router = APIRouter()


@router.get("", response_model=ApiResponse[FooterRead], name="public.footer:get")
def get_public_footer(
    db: Session = Depends(get_db),
) -> ApiResponse[FooterRead]:
    footer = get_footer(db)

    return ApiResponse(
        ok=True,
        data=footer,
        meta=ApiMeta(resource="public.footer", action="get"),
        error=None,
    )
