from __future__ import annotations

from fastapi import APIRouter, Depends, status

from app.api.deps import require_admin
from app.api.errors import ApiException
from app.cms.templates._service import get_template, list_templates
from app.schemas.api_response import (
    ApiAction,
    ApiListData,
    ApiMeta,
    ApiResource,
    ApiResponse,
    TemplateData,
)
from app.schemas.page_templates import PageTemplateDetail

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
    response_model=ApiResponse[ApiListData[PageTemplateDetail]],
    name="admin.page_templates:list",
)
def get_page_templates(
    _: None = Depends(require_admin),
) -> ApiResponse[ApiListData[PageTemplateDetail]]:
    templates = [
        PageTemplateDetail.model_validate(template)
        for template in list_templates()
    ]

    return ApiResponse(
        ok=True,
        data=ApiListData(items=templates),
        meta=template_meta("list", count=len(templates)),
        error=None,
    )


@router.get(
    "/{template}",
    response_model=ApiResponse[TemplateData[PageTemplateDetail]],
    name="admin.page_templates:get",
)
def get_page_template(
    template: str,
    _: None = Depends(require_admin),
) -> ApiResponse[TemplateData[PageTemplateDetail]]:
    metadata = get_template(template)

    if metadata is None:
        raise template_not_found(template)

    return ApiResponse(
        ok=True,
        data=TemplateData(template=PageTemplateDetail.model_validate(metadata)),
        meta=template_meta("get"),
        error=None,
    )
