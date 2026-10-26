from __future__ import annotations

from typing import Annotated, Any

from fastapi import (
    APIRouter,
    Depends,
    Form,
    HTTPException,
    Query,
    status,
)
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.api.errors import ApiException
from app.db import get_db
from app.schemas.api_response import (
    ApiAction,
    ApiListData,
    ApiMeta,
    ApiResponse,
    MediaData,
    MediaDeleteData,
)
from app.schemas.media import (
    MediaLabelsRead,
    MediaRead,
    MediaUpdate,
    MediaUploadRequest,
)
from app.services.media.commands import (
    delete_admin_media_db,
    save_admin_media_db,
)
from app.services.media.images.uploads import process_upload_db
from app.services.media.queries import (
    get_admin_media_db,
    get_admin_media_labels_db,
    list_admin_media_db,
)

router = APIRouter()

RESOURCE = "admin.media"


def media_meta(action: ApiAction, count: int | None = None) -> ApiMeta:
    return ApiMeta(resource=RESOURCE, action=action, count=count)


def media_api_exception(exc: HTTPException, action: ApiAction) -> ApiException:
    status_code = int(exc.status_code)
    message = str(exc.detail or "Media request failed")

    if status_code == status.HTTP_404_NOT_FOUND:
        code = "ADMIN_MEDIA_NOT_FOUND"
    elif status_code == status.HTTP_413_REQUEST_ENTITY_TOO_LARGE:
        code = "ADMIN_MEDIA_UPLOAD_TOO_LARGE"
    else:
        code = "ADMIN_MEDIA_INVALID_REQUEST"

    return ApiException(
        status_code=status_code,
        resource=RESOURCE,
        action=action,
        code=code,
        message=message,
    )


@router.get(
    "",
    response_model=ApiResponse[ApiListData[MediaRead]],
    summary="List admin image media",
    name="admin.media:list",
)
def list_image_media_admin(
    media_role: str | None = Query(None),
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[ApiListData[dict[str, Any]]]:
    media = list_admin_media_db(db, media_role=media_role)

    return ApiResponse(
        ok=True,
        data=ApiListData(items=media),
        meta=media_meta("list", count=len(media)),
        error=None,
    )


@router.get(
    "/labels",
    response_model=ApiResponse[MediaLabelsRead],
    summary="List admin media labels",
    name="admin.media:get",
)
def get_media_labels_admin(
    media_role: str | None = Query(None),
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[dict[str, Any]]:
    labels = get_admin_media_labels_db(db, media_role=media_role)

    return ApiResponse(
        ok=True,
        data=labels,
        meta=media_meta("get"),
        error=None,
    )


@router.get(
    "/{file_key}",
    response_model=ApiResponse[MediaData[MediaRead]],
    summary="Get admin image media",
    name="admin.media:get",
)
def get_image_media_admin(
    file_key: str,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[MediaData[dict[str, Any]]]:
    try:
        media = get_admin_media_db(db, file_key)
    except HTTPException as exc:
        raise media_api_exception(exc, "get")

    return ApiResponse(
        ok=True,
        data=MediaData(media=media),
        meta=media_meta("get"),
        error=None,
    )


@router.post(
    "/upload",
    response_model=ApiResponse[MediaData[MediaRead]],
    summary="Upload image media",
    name="admin.media:create",
)
async def upload_image_media_admin(
    form: Annotated[MediaUploadRequest, Form(media_type="multipart/form-data")],
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[MediaData[dict[str, Any]]]:
    raw = await form.file.read()

    try:
        media = process_upload_db(
            db, request=form, raw=raw, content_type=form.file.content_type
        )
    except HTTPException as exc:
        raise media_api_exception(exc, "create")

    return ApiResponse(
        ok=True,
        data=MediaData(media=media),
        meta=media_meta("create"),
        error=None,
    )


@router.post(
    "/{file_key}/save",
    response_model=ApiResponse[MediaData[MediaRead]],
    summary="Save image media",
    name="admin.media:update",
)
async def save_image_media_admin(
    file_key: str,
    form: Annotated[MediaUpdate, Form(media_type="multipart/form-data")],
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[MediaData[dict[str, Any]]]:
    raw: bytes | None = None
    content_type: str | None = None
    if form.file is not None:
        content_type = form.file.content_type
        raw = await form.file.read()

    try:
        media = save_admin_media_db(
            db,
            file_key,
            update=form,
            raw=raw,
            content_type=content_type,
        )
    except HTTPException as exc:
        raise media_api_exception(exc, "update")

    return ApiResponse(
        ok=True,
        data=MediaData(media=media),
        meta=media_meta("update"),
        error=None,
    )


@router.delete(
    "/{file_key}",
    response_model=ApiResponse[MediaDeleteData[MediaRead]],
    summary="Delete image media",
    name="admin.media:delete",
)
def delete_image_media_admin(
    file_key: str,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[MediaDeleteData[dict[str, Any]]]:
    try:
        result = delete_admin_media_db(db, file_key)
    except HTTPException as exc:
        raise media_api_exception(exc, "delete")

    return ApiResponse(
        ok=True,
        data=MediaDeleteData(
            deleted=bool(result.get("deleted", True)),
            soft_deleted=bool(result.get("soft_deleted", True)),
            file_key=str(result["file_key"]),
            media=result.get("media"),
        ),
        meta=media_meta("delete"),
        error=None,
    )
