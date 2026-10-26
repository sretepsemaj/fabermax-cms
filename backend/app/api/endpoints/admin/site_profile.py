from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.site_profile import SiteProfileRead, SiteProfileUpdate
from app.services.site_profile.commands import update_site_profile
from app.services.site_profile.queries import get_site_profile

router = APIRouter()


@router.get("", response_model=ApiResponse[SiteProfileRead], name="admin.site_profile:get")
def get_admin_site_profile(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[SiteProfileRead]:
    profile = get_site_profile(db)

    return ApiResponse(
        ok=True,
        data=profile,
        meta=ApiMeta(resource="admin.site_profile", action="get"),
        error=None,
    )


@router.post("", response_model=ApiResponse[SiteProfileRead], name="admin.site_profile:update")
def post_admin_site_profile(
    payload: SiteProfileUpdate,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[SiteProfileRead]:
    profile = update_site_profile(db, payload)

    return ApiResponse(
        ok=True,
        data=profile,
        meta=ApiMeta(resource="admin.site_profile", action="update"),
        error=None,
    )

