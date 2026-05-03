from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import require_admin
from app.cms.templates._service import get_template, list_templates
from app.schemas.page_templates import PageTemplateDetail

router = APIRouter()


@router.get("/page-templates", response_model=list[PageTemplateDetail])
def get_page_templates(_: None = Depends(require_admin)) -> list[dict[str, Any]]:
    return list_templates()


@router.get("/page-templates/{template}", response_model=PageTemplateDetail)
def get_page_template(
    template: str,
    _: None = Depends(require_admin),
) -> dict[str, Any]:
    metadata = get_template(template)

    if metadata is None:
        raise HTTPException(
            status_code=404,
            detail=f"Page template not found: {str(template or '').strip() or 'empty'}",
        )

    return metadata
