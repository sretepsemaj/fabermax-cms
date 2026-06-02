from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.orion import (
    OrionSiteApplyRequest,
    OrionSiteCapabilitiesData,
    OrionSiteDecisionData,
    OrionSiteDecisionRequest,
    OrionSitePatchProposalData,
    OrionSitePatchProposalRequest,
    OrionSiteProposalData,
    OrionSiteProposalRequest,
    OrionSiteSummaryData,
    OrionSiteSummaryRequest,
)
from app.schemas.site_config import SiteConfigRead
from app.services.orion.site_config import (
    apply_site_proposal,
    decide_site_route,
    get_site_capabilities,
    propose_site_patch,
    propose_site_from_summary,
    summarize_site_context,
)

router = APIRouter()


@router.get("/capabilities", response_model=ApiResponse[OrionSiteCapabilitiesData])
def get_orion_site_capabilities(
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteCapabilitiesData]:
    capabilities = get_site_capabilities()

    return ApiResponse(
        ok=True,
        data=OrionSiteCapabilitiesData(capabilities=capabilities),
        meta=ApiMeta(resource="admin.orion.site", action="capabilities"),
        error=None,
    )


@router.post("/decide", response_model=ApiResponse[OrionSiteDecisionData])
def post_orion_site_decide(
    payload: OrionSiteDecisionRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteDecisionData]:
    decision = decide_site_route(
        payload.message,
        current_draft=payload.current_draft,
        card_key=payload.card_key,
        current_card_draft=payload.current_card_draft,
        saved_card_values=payload.saved_card_values,
    )

    return ApiResponse(
        ok=True,
        data=OrionSiteDecisionData(decision=decision),
        meta=ApiMeta(resource="admin.orion.site", action="decide"),
        error=None,
    )


@router.post("/summary", response_model=ApiResponse[OrionSiteSummaryData])
def post_orion_site_summary(
    payload: OrionSiteSummaryRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteSummaryData]:
    summary = summarize_site_context(
        payload.message,
        current_summary=payload.current_summary,
        card_key=payload.card_key,
        current_card_draft=payload.current_card_draft,
    )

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


@router.post("/patch", response_model=ApiResponse[OrionSitePatchProposalData])
def post_orion_site_patch(
    payload: OrionSitePatchProposalRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSitePatchProposalData]:
    patch = propose_site_patch(payload.message, current_summary=payload.current_summary)

    return ApiResponse(
        ok=True,
        data=OrionSitePatchProposalData(patch=patch),
        meta=ApiMeta(resource="admin.orion.site", action="propose"),
        error=None,
    )


@router.post("/apply", response_model=ApiResponse[SiteConfigRead])
def post_orion_site_apply(
    payload: OrionSiteApplyRequest,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[SiteConfigRead]:
    site = apply_site_proposal(db, payload.proposal)

    return ApiResponse(
        ok=True,
        data=site,
        meta=ApiMeta(resource="admin.orion.site", action="apply"),
        error=None,
    )
