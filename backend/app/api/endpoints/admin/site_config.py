from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.site_config import (
    ReadyPaletteRead,
    SiteConfigRead,
    SiteConfigReplace,
    SiteConfigUpdate,
    StyleGuideData,
    StyleGuideUpdate,
)
from app.services.site_config.commands import replace_site_config, update_site_config
from app.services.site_config.palette import ready_palette_list
from app.services.site_config.queries import get_site_config
from app.services.site_config.style_guide import get_style_guide, set_style_guide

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


@router.get("/palettes", response_model=ApiResponse[list[ReadyPaletteRead]], name="admin.site_config:get")
def get_admin_ready_palettes(
    _: None = Depends(require_admin),
) -> ApiResponse[list[ReadyPaletteRead]]:
    return ApiResponse(
        ok=True,
        data=[ReadyPaletteRead.model_validate(ready) for ready in ready_palette_list()],
        meta=ApiMeta(resource="admin.site_config", action="get"),
        error=None,
    )


@router.get("/style-guide", response_model=ApiResponse[StyleGuideData], name="admin.site_config:get")
def get_admin_style_guide(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[StyleGuideData]:
    return ApiResponse(
        ok=True,
        data=StyleGuideData(style_guide=get_style_guide(db)),
        meta=ApiMeta(resource="admin.site_config", action="get"),
        error=None,
    )


@router.put("/style-guide", response_model=ApiResponse[StyleGuideData], name="admin.site_config:update")
def put_admin_style_guide(
    payload: StyleGuideUpdate,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[StyleGuideData]:
    return ApiResponse(
        ok=True,
        data=StyleGuideData(style_guide=set_style_guide(db, payload.style_guide)),
        meta=ApiMeta(resource="admin.site_config", action="update"),
        error=None,
    )
