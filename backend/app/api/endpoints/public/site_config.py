from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.site_config import SiteConfigRead
from app.services.site_config.queries import get_site_config

router = APIRouter()


@router.get("", response_model=ApiResponse[SiteConfigRead], name="public.site_config:get")
def get_public_site_config(
    db: Session = Depends(get_db),
) -> ApiResponse[SiteConfigRead]:
    site_config = get_site_config(db)

    return ApiResponse(
        ok=True,
        data=site_config,
        meta=ApiMeta(resource="public.site_config", action="get"),
        error=None,
    )
