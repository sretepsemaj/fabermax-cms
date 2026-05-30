from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.site import SiteSettingsPatch, SiteSettingsRead, SiteSettingsUpdate
from app.services.site.commands import patch_site_settings, update_site_settings
from app.services.site.queries import get_site_settings

router = APIRouter()


@router.get("", response_model=ApiResponse[SiteSettingsRead])
def get_admin_site(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[SiteSettingsRead]:
    site = get_site_settings(db)

    return ApiResponse(
        ok=True,
        data=site,
        meta=ApiMeta(resource="admin.site", action="get"),
        error=None,
    )


@router.post("", response_model=ApiResponse[SiteSettingsRead])
def post_admin_site(
    payload: SiteSettingsUpdate,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[SiteSettingsRead]:
    site = update_site_settings(db, payload)

    return ApiResponse(
        ok=True,
        data=site,
        meta=ApiMeta(resource="admin.site", action="update"),
        error=None,
    )


@router.patch("", response_model=ApiResponse[SiteSettingsRead])
def patch_admin_site(
    payload: SiteSettingsPatch,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[SiteSettingsRead]:
    site = patch_site_settings(db, payload)

    return ApiResponse(
        ok=True,
        data=site,
        meta=ApiMeta(resource="admin.site", action="update"),
        error=None,
    )
