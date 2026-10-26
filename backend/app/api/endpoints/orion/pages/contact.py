from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse, PageData
from app.schemas.cms_pages import CmsPageRead
from app.schemas.orion import (
    OrionContactApplyRequest,
    OrionContactContextData,
    OrionContactProposalData,
    OrionContactProposalRequest,
    OrionContactSummaryData,
    OrionContactSummaryRequest,
)
from app.services.orion.pages.contact import (
    apply_contact_page_proposal,
    get_contact_page_context,
    propose_contact_page_from_summary,
    summarize_contact_page_context,
)

router = APIRouter()

ORION_CONTACT_RESOURCE = "admin.orion.pages.contact"


@router.get("/context", response_model=ApiResponse[OrionContactContextData], name="admin.orion.pages.contact:context")
def get_orion_contact_context(
    _: None = Depends(require_admin),
) -> ApiResponse[OrionContactContextData]:
    context = get_contact_page_context()

    return ApiResponse(
        ok=True,
        data=OrionContactContextData(context=context),
        meta=ApiMeta(resource=ORION_CONTACT_RESOURCE, action="context"),
        error=None,
    )


@router.post("/summary", response_model=ApiResponse[OrionContactSummaryData], name="admin.orion.pages.contact:summarize")
def post_orion_contact_summary(
    payload: OrionContactSummaryRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionContactSummaryData]:
    summary = summarize_contact_page_context(
        message=payload.message,
        page_id=payload.page_id,
        current_content=payload.current_content,
    )

    return ApiResponse(
        ok=True,
        data=OrionContactSummaryData(summary=summary),
        meta=ApiMeta(resource=ORION_CONTACT_RESOURCE, action="summarize"),
        error=None,
    )


@router.post("/proposal", response_model=ApiResponse[OrionContactProposalData], name="admin.orion.pages.contact:propose")
def post_orion_contact_proposal(
    payload: OrionContactProposalRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionContactProposalData]:
    proposal = propose_contact_page_from_summary(
        payload.summary,
        content=payload.content,
    )

    return ApiResponse(
        ok=True,
        data=OrionContactProposalData(proposal=proposal),
        meta=ApiMeta(resource=ORION_CONTACT_RESOURCE, action="propose"),
        error=None,
    )


@router.post("/apply", response_model=ApiResponse[PageData[CmsPageRead]], name="admin.orion.pages.contact:apply")
def post_orion_contact_apply(
    payload: OrionContactApplyRequest,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[PageData[CmsPageRead]]:
    page = apply_contact_page_proposal(
        db,
        page_id=payload.page_id,
        proposal=payload.proposal,
    )
    page_data = CmsPageRead.model_validate(page)

    return ApiResponse(
        ok=True,
        data=PageData(page=page_data),
        meta=ApiMeta(resource=ORION_CONTACT_RESOURCE, action="apply"),
        error=None,
    )
