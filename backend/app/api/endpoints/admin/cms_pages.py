# backend/app/api/endpoints/admin/cms_pages.py

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import bind_admin_site, require_admin
from app.api.errors import ApiException
from app.db import get_db
from app.schemas.api_response import (
    ApiAction,
    ApiListData,
    ApiMeta,
    ApiResponse,
    DeleteData,
    PageData,
)
from app.schemas.cms_pages import (
    CmsPageAdminRead,
    CmsPageCreate,
    CmsPageRead,
    CmsPageUpdate,
    PagePreviewRequest,
)
from app.services.cms_pages._serializers import serialize_page_row
from app.services.cms_pages.commands import (
    create_admin_page_db,
    delete_admin_page_db,
    update_admin_page_db,
)
from app.services.cms_pages.preview import preview_admin_page
from app.services.cms_pages.queries import (
    get_admin_page_by_id_db,
    list_admin_pages_db,
)
from app.services.sites.access import SiteContext

router = APIRouter()

RESOURCE = "admin.pages"


def page_meta(action: ApiAction, count: int | None = None) -> ApiMeta:
    return ApiMeta(resource=RESOURCE, action=action, count=count)


def page_not_found(action: ApiAction) -> ApiException:
    return ApiException(
        status_code=status.HTTP_404_NOT_FOUND,
        resource=RESOURCE,
        action=action,
        code="ADMIN_PAGE_NOT_FOUND",
        message="Page not found",
    )


@router.get(
    "",
    response_model=ApiResponse[ApiListData[CmsPageAdminRead]],
    name="admin.pages:list",
)
def get_pages(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[ApiListData[dict[str, Any]]]:
    pages = list_admin_pages_db(db)

    return ApiResponse(
        ok=True,
        data=ApiListData(items=pages),
        meta=page_meta("list", count=len(pages)),
        error=None,
    )


@router.get(
    "/{id}",
    response_model=ApiResponse[PageData[CmsPageAdminRead]],
    name="admin.pages:get",
)
def get_page(
    id: int,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[PageData[dict[str, Any]]]:
    page = get_admin_page_by_id_db(db, id)

    if page is None:
        raise page_not_found("get")

    return ApiResponse(
        ok=True,
        data=PageData(page={**serialize_page_row(page), "seo_unchecked": page.seo_unchecked}),
        meta=page_meta("get"),
        error=None,
    )


@router.post(
    "",
    response_model=ApiResponse[PageData[CmsPageRead]],
    status_code=status.HTTP_201_CREATED,
    name="admin.pages:create",
)
def post_page(
    payload: CmsPageCreate,
    context: SiteContext = Depends(bind_admin_site),
    db: Session = Depends(get_db),
) -> ApiResponse[PageData[dict[str, Any]]]:
    page = create_admin_page_db(db, payload, may_edit_layouts=context.role == "operator")

    return ApiResponse(
        ok=True,
        data=PageData(page=page),
        meta=page_meta("create"),
        error=None,
    )


@router.patch(
    "/{id}",
    response_model=ApiResponse[PageData[CmsPageRead]],
    name="admin.pages:update",
)
def patch_page(
    id: int,
    payload: CmsPageUpdate,
    context: SiteContext = Depends(bind_admin_site),
    db: Session = Depends(get_db),
) -> ApiResponse[PageData[dict[str, Any]]]:
    page = get_admin_page_by_id_db(db, id)

    if page is None:
        raise page_not_found("update")

    updated_page = update_admin_page_db(db, page, payload, may_edit_layouts=context.role == "operator")

    return ApiResponse(
        ok=True,
        data=PageData(page=updated_page),
        meta=page_meta("update"),
        error=None,
    )


@router.post(
    "/{id}/preview",
    response_model=ApiResponse[PageData[CmsPageRead]],
    name="admin.pages:preview",
)
def post_page_preview(
    id: int,
    payload: PagePreviewRequest,
    context: SiteContext = Depends(bind_admin_site),
    db: Session = Depends(get_db),
) -> ApiResponse[PageData[dict[str, Any]]]:
    """The page as it would look with this content; nothing is saved."""
    page = get_admin_page_by_id_db(db, id)

    if page is None:
        raise page_not_found("preview")

    previewed = preview_admin_page(page, payload.content, may_edit_layouts=context.role == "operator")

    return ApiResponse(
        ok=True,
        data=PageData(page=previewed),
        meta=page_meta("preview"),
        error=None,
    )


@router.delete(
    "/{id}",
    response_model=ApiResponse[DeleteData],
    name="admin.pages:delete",
)
def remove_page(
    id: int,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[DeleteData]:
    page = get_admin_page_by_id_db(db, id)

    if page is None:
        raise page_not_found("delete")

    delete_admin_page_db(db, page)

    return ApiResponse(
        ok=True,
        data=DeleteData(id=id),
        meta=page_meta("delete"),
        error=None,
    )
