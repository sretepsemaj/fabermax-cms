from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.assets.assets import AssetItem
from app.services.assets.queries import (
    list_public_assets_db,
    list_public_featured_assets_db,
)

router = APIRouter()


@router.get("", response_model=list[AssetItem])
def list_public_assets(
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    return list_public_assets_db(db)


@router.get("/featured", response_model=list[AssetItem])
def list_public_featured_assets(
    limit: int = Query(12, ge=1, le=50),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    return list_public_featured_assets_db(db, limit=limit)