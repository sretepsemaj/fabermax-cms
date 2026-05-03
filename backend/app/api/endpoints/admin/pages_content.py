from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.cms.templates import _registry as template_registry
from app.cms.templates._service import get_template
from app.db import get_db
from app.schemas.cms_pages import CmsPageCreate, CmsPageRead, CmsPageUpdate
from app.services.cms_pages import (
    create_page,
    delete_page,
    get_page_by_id,
    list_admin_pages,
    update_page,
)

router = APIRouter()


def _payload_to_dict(
    payload: CmsPageCreate | CmsPageUpdate, *, exclude_unset: bool
) -> dict[str, Any]:
    if hasattr(payload, "model_dump"):
        return payload.model_dump(exclude_unset=exclude_unset)
    return payload.dict(exclude_unset=exclude_unset)


def _normalize_template_content(template: str, content: Any) -> Any:
    definition = template_registry.get_template_definition(template)
    if template == "content" and definition:
        return definition["normalize_content"](content)

    metadata = get_template(template)
    if metadata is None:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown page template: {str(template or '').strip() or 'empty'}",
        )

    structured_fields = metadata["structured_fields"]
    if not structured_fields:
        return content

    if content is None:
        raw_content: dict[str, Any] = {}
    elif isinstance(content, dict):
        raw_content = content
    else:
        raise HTTPException(
            status_code=400,
            detail="Structured templates require content to be a JSON object or null",
        )

    normalized: dict[str, str] = {}
    for field in structured_fields:
        field_name = field["name"]
        field_input = field["input"]
        raw_value = raw_content.get(field_name, "")

        if raw_value is None:
            value = ""
        elif isinstance(raw_value, str):
            value = raw_value if field_input == "textarea" else raw_value.strip()
        else:
            value = str(raw_value)
            if field_input != "textarea":
                value = value.strip()

        normalized[field_name] = value

    return normalized


def _normalize_create_payload(payload: CmsPageCreate) -> CmsPageCreate:
    data = _payload_to_dict(payload, exclude_unset=False)
    template = str(data.get("template") or "").strip().lower()
    if not get_template(template):
        raise HTTPException(
            status_code=400, detail=f"Unknown page template: {template or 'empty'}"
        )

    data["template"] = template
    data["content"] = _normalize_template_content(template, data.get("content"))
    return CmsPageCreate(**data)


def _normalize_update_payload(
    payload: CmsPageUpdate, current_template: str, current_content: Any
) -> CmsPageUpdate:
    data = _payload_to_dict(payload, exclude_unset=True)
    if "template" not in data and "content" not in data:
        return payload

    template = str(data.get("template") or current_template or "").strip().lower()
    if not get_template(template):
        raise HTTPException(
            status_code=400, detail=f"Unknown page template: {template or 'empty'}"
        )

    content = data["content"] if "content" in data else current_content
    data["template"] = template
    data["content"] = _normalize_template_content(template, content)
    return CmsPageUpdate(**data)


@router.get("/pages", response_model=list[CmsPageRead])
def get_pages(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return list_admin_pages(db)


@router.get("/pages/{id}", response_model=CmsPageRead)
def get_page(
    id: int,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    page = get_page_by_id(db, id)
    return CmsPageRead(
        id=page.id,
        title=page.title,
        path=page.path,
        template=page.template,
        published=page.published,
        show_in_nav=page.show_in_nav,
        nav_label=page.nav_label,
        nav_order=page.nav_order,
        seo_title=page.seo_title,
        seo_description=page.seo_description,
        content=page.content_json,
        created_at=page.created_at,
        updated_at=page.updated_at,
    )


@router.post("/pages", response_model=CmsPageRead)
def post_page(
    payload: CmsPageCreate,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return create_page(db, _normalize_create_payload(payload))


@router.patch("/pages/{id}", response_model=CmsPageRead)
def patch_page(
    id: int,
    payload: CmsPageUpdate,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    page = get_page_by_id(db, id)
    normalized_payload = _normalize_update_payload(
        payload, page.template, page.content_json
    )
    return update_page(db, page, normalized_payload)


@router.delete("/pages/{id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_page(
    id: int,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    page = get_page_by_id(db, id)
    delete_page(db, page)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
