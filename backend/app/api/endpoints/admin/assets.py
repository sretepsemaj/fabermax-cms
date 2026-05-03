from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.assets.assets import AssetDeleteResponse, AssetItem
from app.services.assets.commands import (
    delete_asset_db,
    save_asset_db,
)
from app.services.assets.queries import get_asset_db, list_admin_assets_db
from app.services.assets.images.uploads import process_upload_db

router = APIRouter()


@router.get("/", response_model=list[AssetItem], summary="List admin image assets")
def list_image_assets_admin(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    return list_admin_assets_db(db)


@router.get("/{file_key}", response_model=AssetItem, summary="Get admin image asset")
def get_image_asset_admin(
    file_key: str,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return get_asset_db(db, file_key)


@router.post("/upload", response_model=AssetItem, summary="Upload image asset")
async def upload_image_asset_admin(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
    file: UploadFile = File(...),
    collection: str | None = Form(None),
    title: str | None = Form(None),
    description: str | None = Form(None),
    price: str | None = Form(None),
    category: str | None = Form(None),
    tags: str | None = Form(None),
    materials: str | None = Form(None),
    status: str | None = Form("draft"),
    is_featured: str | None = Form(None),
    asset_role: str | None = Form("gallery_image"),
) -> dict[str, Any]:
    raw = await file.read()

    parsed_is_featured = (is_featured or "false").strip().lower() in {
        "true",
        "1",
        "yes",
        "on",
    }

    return process_upload_db(
        db,
        content_type=file.content_type,
        raw=raw,
        collection=collection,
        title=title,
        description=description,
        price=price,
        category=category,
        tags=tags,
        materials=materials,
        status=status or "draft",
        is_featured=parsed_is_featured,
        asset_role=asset_role or "gallery_image",
    )


@router.post("/{file_key}/save", response_model=AssetItem, summary="Save image asset")
async def save_image_asset_admin(
    file_key: str,
    file: UploadFile | None = File(None),
    title: str | None = Form(None),
    description: str | None = Form(None),
    price: str | None = Form(None),
    category: str | None = Form(None),
    collection: str | None = Form(None),
    tags: str | None = Form(None),
    materials: str | None = Form(None),
    status: str | None = Form(None),
    is_featured: str | None = Form(None),
    asset_role: str | None = Form(None),
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    raw: bytes | None = None
    content_type: str | None = None

    if file is not None:
        content_type = file.content_type
        raw = await file.read()

    payload: dict[str, Any] = {}

    if title is not None:
        payload["title"] = title

    if description is not None:
        payload["description"] = description

    if price is not None:
        payload["price"] = price

    if category is not None:
        payload["category"] = category

    if collection is not None:
        payload["collection"] = collection

    if tags is not None:
        payload["tags"] = tags

    if materials is not None:
        payload["materials"] = materials

    if status is not None:
        payload["status"] = status

    if is_featured is not None:
        payload["is_featured"] = is_featured

    if asset_role is not None:
        payload["asset_role"] = asset_role

    return save_asset_db(
        db,
        file_key,
        payload=payload,
        raw=raw,
        content_type=content_type,
    )


@router.delete("/{file_key}", response_model=AssetDeleteResponse, summary="Delete image asset")
def delete_image_asset_admin(
    file_key: str,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return delete_asset_db(db, file_key)