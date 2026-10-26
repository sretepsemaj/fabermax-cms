# backend/app/api/endpoints/public/cms_pages.py

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.errors import ApiException
from app.db import get_db
from app.schemas.api_response import (
    ApiAction,
    ApiListData,
    ApiMeta,
    ApiResponse,
    PageData,
)
from app.schemas.cms_pages import CmsPageRead
from app.services.cms_pages.queries import (
    get_public_page_by_path_db,
    list_public_pages_db,
)

router = APIRouter()

RESOURCE = "public.pages"


def page_meta(action: ApiAction, count: int | None = None) -> ApiMeta:
    return ApiMeta(resource=RESOURCE, action=action, count=count)


def page_not_found(action: ApiAction = "get") -> ApiException:
    return ApiException(
        status_code=status.HTTP_404_NOT_FOUND,
        resource=RESOURCE,
        action=action,
        code="PUBLIC_PAGE_NOT_FOUND",
        message="Page not found",
    )


@router.get(
    "",
    response_model=ApiResponse[ApiListData[CmsPageRead]],
    name="public.pages:list",
)
def list_pages(
    db: Session = Depends(get_db),
) -> ApiResponse[ApiListData[dict[str, Any]]]:
    pages = list_public_pages_db(db)

    return ApiResponse(
        ok=True,
        data=ApiListData(items=pages),
        meta=page_meta("list", count=len(pages)),
        error=None,
    )


@router.get(
    "/by-path",
    response_model=ApiResponse[PageData[CmsPageRead]],
    name="public.pages:get",
)
def get_page_by_path(
    path: str = Query(..., description="Canonical page path, for example /about"),
    db: Session = Depends(get_db),
) -> ApiResponse[PageData[dict[str, Any]]]:
    page = get_public_page_by_path_db(db, path)

    if page is None:
        raise page_not_found("get")

    return ApiResponse(
        ok=True,
        data=PageData(page=page),
        meta=page_meta("get"),
        error=None,
    )
