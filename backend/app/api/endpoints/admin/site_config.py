from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.site_config import SiteConfigRead, SiteConfigReplace, SiteConfigUpdate
from app.services.site_config.commands import replace_site_config, update_site_config
from app.services.site_config.queries import get_site_config

router = APIRouter()


@router.get("", response_model=ApiResponse[SiteConfigRead], name="admin.site_config:get")
def get_admin_site_config(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[SiteConfigRead]:
    site_config = get_site_config(db)

    return ApiResponse(
        ok=True,
        data=site_config,
        meta=ApiMeta(resource="admin.site_config", action="get"),
        error=None,
    )


@router.put("", response_model=ApiResponse[SiteConfigRead], name="admin.site_config:update")
def put_admin_site_config(
    payload: SiteConfigReplace,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[SiteConfigRead]:
    site_config = replace_site_config(db, payload)

    return ApiResponse(
        ok=True,
        data=site_config,
        meta=ApiMeta(resource="admin.site_config", action="update"),
        error=None,
    )


@router.patch("", response_model=ApiResponse[SiteConfigRead], name="admin.site_config:update")
def patch_admin_site_config(
    payload: SiteConfigUpdate,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[SiteConfigRead]:
    site_config = update_site_config(db, payload)

    return ApiResponse(
        ok=True,
        data=site_config,
        meta=ApiMeta(resource="admin.site_config", action="update"),
        error=None,
    )
