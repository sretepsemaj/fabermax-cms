from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.orion import (
    OrionSiteApplyRequest,
    OrionSiteProposalData,
    OrionSiteProposalRequest,
    OrionSiteSummaryData,
    OrionSiteSummaryRequest,
)
from app.schemas.site import SiteSettingsRead
from app.services.orion.site import (
    apply_site_proposal,
    propose_site_from_summary,
    summarize_site_context,
)

router = APIRouter()


@router.post("/summary", response_model=ApiResponse[OrionSiteSummaryData])
def post_orion_site_summary(
    payload: OrionSiteSummaryRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteSummaryData]:
    summary = summarize_site_context(payload.message)

    return ApiResponse(
        ok=True,
        data=OrionSiteSummaryData(summary=summary),
        meta=ApiMeta(resource="admin.orion.site", action="summarize"),
        error=None,
    )


@router.post("/proposal", response_model=ApiResponse[OrionSiteProposalData])
def post_orion_site_proposal(
    payload: OrionSiteProposalRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteProposalData]:
    proposal = propose_site_from_summary(payload.summary)

    return ApiResponse(
        ok=True,
        data=OrionSiteProposalData(proposal=proposal),
        meta=ApiMeta(resource="admin.orion.site", action="propose"),
        error=None,
    )


@router.post("/apply", response_model=ApiResponse[SiteSettingsRead])
def post_orion_site_apply(
    payload: OrionSiteApplyRequest,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[SiteSettingsRead]:
    site = apply_site_proposal(db, payload.proposal)

    return ApiResponse(
        ok=True,
        data=site,
        meta=ApiMeta(resource="admin.orion.site", action="apply"),
        error=None,
    )
