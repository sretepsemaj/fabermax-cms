from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.api_response import ApiAction, ApiListData, ApiMeta, ApiResponse
from app.schemas.assets import AssetItem, AssetLabels
from app.services.assets.queries import (
    get_public_asset_labels_db,
    list_public_assets_db,
    list_public_featured_assets_db,
)

router = APIRouter()

RESOURCE = "public.assets"


def asset_meta(action: ApiAction, count: int | None = None) -> ApiMeta:
    return ApiMeta(resource=RESOURCE, action=action, count=count)


@router.get("", response_model=ApiResponse[ApiListData[AssetItem]])
def list_public_assets(
    limit: int = Query(24, ge=1, le=100),
    offset: int = Query(0, ge=0),
    asset_role: str | None = Query(None),
    collection: str | None = Query(None),
    category: str | None = Query(None),
    featured: bool | None = Query(None),
    sort: str = Query("sort_order"),
    db: Session = Depends(get_db),
) -> ApiResponse[ApiListData[dict[str, Any]]]:
    assets = list_public_assets_db(
        db,
        limit=limit,
        offset=offset,
        asset_role=asset_role,
        collection=collection,
        category=category,
        featured=featured,
        sort=sort,
    )

    return ApiResponse(
        ok=True,
        data=ApiListData(items=assets),
        meta=asset_meta("list", count=len(assets)),
        error=None,
    )


@router.get("/labels", response_model=ApiResponse[AssetLabels])
def get_public_asset_labels(
    asset_role: str = Query("inventory_image"),
    db: Session = Depends(get_db),
) -> ApiResponse[dict[str, Any]]:
    labels = get_public_asset_labels_db(db, asset_role=asset_role)

    return ApiResponse(
        ok=True,
        data=labels,
        meta=asset_meta("get"),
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
