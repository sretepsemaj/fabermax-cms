from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.api_response import ApiAction, ApiListData, ApiMeta, ApiResponse
from app.schemas.media import MediaLabelsRead, MediaPublicRead
from app.schemas.media_vocabulary import MediaPublicSort
from app.services.media.queries import (
    get_public_media_labels_db,
    list_public_featured_media_db,
    list_public_media_db,
)

router = APIRouter()

RESOURCE = "public.media"


def media_meta(action: ApiAction, count: int | None = None) -> ApiMeta:
    return ApiMeta(resource=RESOURCE, action=action, count=count)


@router.get("", response_model=ApiResponse[ApiListData[MediaPublicRead]], name="public.media:list")
def list_public_media(
    limit: int = Query(24, ge=1, le=100),
    offset: int = Query(0, ge=0),
    media_role: str | None = Query(None),
    collection: str | None = Query(None),
    category: str | None = Query(None),
    featured: bool | None = Query(None),
    sort: Annotated[MediaPublicSort, Query()] = "sort_order",
    db: Session = Depends(get_db),
) -> ApiResponse[ApiListData[dict[str, Any]]]:
    media = list_public_media_db(
        db,
        limit=limit,
        offset=offset,
        media_role=media_role,
        collection=collection,
        category=category,
        featured=featured,
        sort=sort,
    )

    return ApiResponse(
        ok=True,
        data=ApiListData(items=media),
        meta=media_meta("list", count=len(media)),
        error=None,
    )


@router.get("/labels", response_model=ApiResponse[MediaLabelsRead], name="public.media:get")
def get_public_media_labels(
    media_role: str = Query("media_image"),
    db: Session = Depends(get_db),
) -> ApiResponse[dict[str, Any]]:
    labels = get_public_media_labels_db(db, media_role=media_role)

    return ApiResponse(
        ok=True,
        data=labels,
        meta=media_meta("get"),
        error=None,
    )


@router.get("/featured", response_model=ApiResponse[ApiListData[MediaPublicRead]], name="public.media:list")
def list_public_featured_media(
    limit: int = Query(12, ge=1, le=50),
    db: Session = Depends(get_db),
) -> ApiResponse[ApiListData[dict[str, Any]]]:
    media = list_public_featured_media_db(db, limit=limit)

    return ApiResponse(
        ok=True,
        data=ApiListData(items=media),
        meta=media_meta("list", count=len(media)),
        error=None,
    )
