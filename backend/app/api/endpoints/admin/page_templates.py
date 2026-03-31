from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import require_admin
from app.core.page_templates import get_template, list_templates

router = APIRouter()


@router.get("/page-templates")
def get_page_templates(_: None = Depends(require_admin)):
    return list_templates()


@router.get("/page-templates/{template}")
def get_page_template(template: str, _: None = Depends(require_admin)):
    metadata = get_template(template)
    if metadata is None:
        raise HTTPException(status_code=404, detail=f"Page template not found: {str(template or '').strip() or 'empty'}")
    return metadata
