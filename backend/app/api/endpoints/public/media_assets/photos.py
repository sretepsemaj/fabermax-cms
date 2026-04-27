from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.media_assets.photos import PhotoImageItem
from app.services.media_assets.photos import (
    get_public_image_by_path_db,
    list_public_featured_images_db,
    list_public_images_db,
)

router = APIRouter()


@router.get("", response_model=list[PhotoImageItem])
def list_images(db: Session = Depends(get_db)) -> list[dict[str, Any]]:
    return list_public_images_db(db)


@router.get("/featured", response_model=list[PhotoImageItem])
def list_featured_images(
    limit: int = Query(12, ge=1, le=50),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    return list_public_featured_images_db(db, limit=limit)


@router.get("/path/{section}/{category}/{slug}", response_model=PhotoImageItem)
def get_public_image_by_path(
    section: str,
    category: str,
    slug: str,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return get_public_image_by_path_db(db, section, category, slug)