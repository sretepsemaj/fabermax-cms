from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.api_response import ApiAction, ApiListData, ApiMeta, ApiResponse
from app.schemas.assets.assets import AssetItem
from app.services.assets.queries import (
    list_public_assets_db,
    list_public_featured_assets_db,
)

router = APIRouter()

RESOURCE = "public.assets"


def asset_meta(action: ApiAction, count: int | None = None) -> ApiMeta:
    return ApiMeta(resource=RESOURCE, action=action, count=count)


@router.get("", response_model=ApiResponse[ApiListData[AssetItem]])
def list_public_assets(
    db: Session = Depends(get_db),
) -> ApiResponse[ApiListData[dict[str, Any]]]:
    assets = list_public_assets_db(db)

    return ApiResponse(
        ok=True,
        data=ApiListData(items=assets),
        meta=asset_meta("list", count=len(assets)),
        error=None,
    )


@router.get("/featured", response_model=ApiResponse[ApiListData[AssetItem]])
def list_public_featured_assets(
    limit: int = Query(12, ge=1, le=50),
    db: Session = Depends(get_db),
) -> ApiResponse[ApiListData[dict[str, Any]]]:
    assets = list_public_featured_assets_db(db, limit=limit)

    return ApiResponse(
        ok=True,
        data=ApiListData(items=assets),
        meta=asset_meta("list", count=len(assets)),
        error=None,
    )

