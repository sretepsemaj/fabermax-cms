from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.api.errors import ApiException
from app.db import get_db
from app.schemas.api_response import (
    ApiAction,
    ApiListData,
    ApiMeta,
    ApiResponse,
    AssetData,
    AssetDeleteData,
)
from app.schemas.assets import AssetItem, AssetLabels
from app.services.assets.commands import (
    delete_admin_asset_db,
    save_admin_asset_db,
)
from app.services.assets.images.uploads import process_upload_db
from app.services.assets.queries import (
    get_admin_asset_db,
    get_admin_asset_labels_db,
    list_admin_assets_db,
)

router = APIRouter()

RESOURCE = "admin.assets"


def asset_meta(action: ApiAction, count: int | None = None) -> ApiMeta:
    return ApiMeta(resource=RESOURCE, action=action, count=count)


def asset_api_exception(exc: HTTPException, action: ApiAction) -> ApiException:
    status_code = int(exc.status_code)
    message = str(exc.detail or "Asset request failed")

    if status_code == status.HTTP_404_NOT_FOUND:
        code = "ADMIN_ASSET_NOT_FOUND"
    elif status_code == status.HTTP_413_REQUEST_ENTITY_TOO_LARGE:
        code = "ADMIN_ASSET_UPLOAD_TOO_LARGE"
    else:
        code = "ADMIN_ASSET_INVALID_REQUEST"

    return ApiException(
        status_code=status_code,
        resource=RESOURCE,
        action=action,
        code=code,
        message=message,
    )


@router.get(
    "",
    response_model=ApiResponse[ApiListData[AssetItem]],
    summary="List admin image assets",
)
def list_image_assets_admin(
    asset_role: str | None = Query(None),
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[ApiListData[dict[str, Any]]]:
    assets = list_admin_assets_db(db, asset_role=asset_role)

    return ApiResponse(
        ok=True,
        data=ApiListData(items=assets),
        meta=asset_meta("list", count=len(assets)),
        error=None,
    )


@router.get(
    "/labels",
    response_model=ApiResponse[AssetLabels],
    summary="List admin asset labels",
)
def get_asset_labels_admin(
    asset_role: str | None = Query(None),
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[dict[str, Any]]:
    labels = get_admin_asset_labels_db(db, asset_role=asset_role)

    return ApiResponse(
        ok=True,
        data=labels,
        meta=asset_meta("get"),
        error=None,
    )


@router.get(
    "/{file_key}",
    response_model=ApiResponse[AssetData[AssetItem]],
    summary="Get admin image asset",
)
def get_image_asset_admin(
    file_key: str,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[AssetData[dict[str, Any]]]:
    try:
        asset = get_admin_asset_db(db, file_key)
    except HTTPException as exc:
        raise asset_api_exception(exc, "get")

    return ApiResponse(
        ok=True,
        data=AssetData(asset=asset),
        meta=asset_meta("get"),
        error=None,
    )


@router.post(
    "/upload",
    response_model=ApiResponse[AssetData[AssetItem]],
    summary="Upload image asset",
)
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
    asset_role: str | None = Form("inventory_image"),
) -> ApiResponse[AssetData[dict[str, Any]]]:
    raw = await file.read()

    parsed_is_featured = (is_featured or "false").strip().lower() in {
        "true",
        "1",
        "yes",
        "on",
    }

    try:
        asset = process_upload_db(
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
            asset_role=asset_role or "inventory_image",
        )
    except HTTPException as exc:
        raise asset_api_exception(exc, "create")

    return ApiResponse(
        ok=True,
        data=AssetData(asset=asset),
        meta=asset_meta("create"),
        error=None,
    )


@router.post(
    "/{file_key}/save",
    response_model=ApiResponse[AssetData[AssetItem]],
    summary="Save image asset",
)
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
) -> ApiResponse[AssetData[dict[str, Any]]]:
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

    try:
        asset = save_admin_asset_db(
            db,
            file_key,
            payload=payload,
            raw=raw,
            content_type=content_type,
        )
    except HTTPException as exc:
        raise asset_api_exception(exc, "update")

    return ApiResponse(
        ok=True,
        data=AssetData(asset=asset),
        meta=asset_meta("update"),
        error=None,
    )


@router.delete(
    "/{file_key}",
    response_model=ApiResponse[AssetDeleteData[AssetItem]],
    summary="Delete image asset",
)
def delete_image_asset_admin(
    file_key: str,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[AssetDeleteData[dict[str, Any]]]:
    try:
        result = delete_admin_asset_db(db, file_key)
    except HTTPException as exc:
        raise asset_api_exception(exc, "delete")

    return ApiResponse(
        ok=True,
        data=AssetDeleteData(
            deleted=bool(result.get("deleted", True)),
            soft_deleted=bool(result.get("soft_deleted", True)),
            file_key=str(result["file_key"]),
            asset=result.get("asset"),
        ),
        meta=asset_meta("delete"),
        error=None,
    )
