from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.site_settings import SiteSettingsRead
from app.services.site_settings import read_site_settings

router = APIRouter()


@router.get("", response_model=ApiResponse[SiteSettingsRead],
    summary="Get public site settings",
    description=(
        "Returns public site identity, typography, theme, and default SEO settings. "
        "Response uses the standard API envelope."
    ),
    response_description="The public site settings wrapped in the standard API envelope.",
)
def get_site(db: Session = Depends(get_db)) -> ApiResponse[SiteSettingsRead]:
    site = read_site_settings(db)

    return ApiResponse(
        ok=True,
        data=site,
        meta=ApiMeta(resource="public.site", action="get"),
        error=None,
    )
