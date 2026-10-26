from __future__ import annotations

from fastapi import APIRouter, Depends, status

from app.api.deps import require_admin
from app.api.errors import ApiException
from app.schemas.api_response import (
    ApiAction,
    ApiListData,
    ApiMeta,
    ApiResource,
    ApiResponse,
    TemplateData,
)
from app.schemas.page_templates import PageTemplateRead
from app.services.page_templates.queries import (
    get_page_template_read,
    list_page_template_reads,
)

router = APIRouter()

RESOURCE: ApiResource = "admin.page_templates"


def template_meta(action: ApiAction, count: int | None = None) -> ApiMeta:
    return ApiMeta(resource=RESOURCE, action=action, count=count)


def template_not_found(template: str) -> ApiException:
    normalized = str(template or "").strip() or "empty"

    return ApiException(
        status_code=status.HTTP_404_NOT_FOUND,
        resource=RESOURCE,
        action="get",
        code="ADMIN_PAGE_TEMPLATE_NOT_FOUND",
        message=f"Page template not found: {normalized}",
    )


@router.get(
    "",
    response_model=ApiResponse[ApiListData[PageTemplateRead]],
    name="admin.page_templates:list",
)
def get_page_templates(
    _: None = Depends(require_admin),
) -> ApiResponse[ApiListData[PageTemplateRead]]:
    templates = list_page_template_reads()

    return ApiResponse(
        ok=True,
        data=ApiListData(items=templates),
        meta=template_meta("list", count=len(templates)),
        error=None,
    )


@router.get(
    "/{template}",
    response_model=ApiResponse[TemplateData[PageTemplateRead]],
    name="admin.page_templates:get",
)
def get_page_template(
    template: str,
    _: None = Depends(require_admin),
) -> ApiResponse[TemplateData[PageTemplateRead]]:
    read = get_page_template_read(template)

    if read is None:
        raise template_not_found(template)

    return ApiResponse(
        ok=True,
        data=TemplateData(template=read),
        meta=template_meta("get"),
        error=None,
    )
