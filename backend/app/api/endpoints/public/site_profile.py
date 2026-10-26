from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.site_profile import SiteProfileRead
from app.services.site_profile.queries import get_site_profile

router = APIRouter()


@router.get("", response_model=ApiResponse[SiteProfileRead], name="public.site_profile:get")
def get_public_site_profile(
    db: Session = Depends(get_db),
) -> ApiResponse[SiteProfileRead]:
    profile = get_site_profile(db)

    return ApiResponse(
        ok=True,
        data=profile,
        meta=ApiMeta(resource="public.site_profile", action="get"),
        error=None,
    )
