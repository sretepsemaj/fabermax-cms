from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.orion import (
    OrionSiteProfileApplyRequest,
    OrionSiteProfileCapabilitiesData,
    OrionSiteProfileDecisionData,
    OrionSiteProfileDecisionRequest,
    OrionSiteProfileIntentData,
    OrionSiteProfileIntentRequest,
    OrionSiteProfileProposalData,
    OrionSiteProfileProposalRequest,
    OrionSiteProfileSummaryData,
    OrionSiteProfileSummaryRequest,
)
from app.schemas.site_profile import SiteProfileRead
from app.services.orion.site_profile import (
    apply_site_profile_proposal,
    classify_site_profile_intent,
    decide_site_profile_route,
    get_site_profile_capabilities,
    propose_site_profile_from_summary,
    summarize_site_profile_context,
)

router = APIRouter()


@router.get("/capabilities", response_model=ApiResponse[OrionSiteProfileCapabilitiesData])
def get_orion_site_profile_capabilities(
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteProfileCapabilitiesData]:
    capabilities = get_site_profile_capabilities()

    return ApiResponse(
        ok=True,
        data=OrionSiteProfileCapabilitiesData(capabilities=capabilities),
        meta=ApiMeta(resource="admin.orion.site_profile", action="capabilities"),
        error=None,
    )


@router.post("/decide", response_model=ApiResponse[OrionSiteProfileDecisionData])
def post_orion_site_profile_decide(
    payload: OrionSiteProfileDecisionRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteProfileDecisionData]:
    decision = decide_site_profile_route(
        payload.message,
        current_draft=payload.current_draft,
    )

    return ApiResponse(
        ok=True,
        data=OrionSiteProfileDecisionData(decision=decision),
        meta=ApiMeta(resource="admin.orion.site_profile", action="decide"),
        error=None,
    )


@router.post("/summary", response_model=ApiResponse[OrionSiteProfileSummaryData])
def post_orion_site_profile_summary(
    payload: OrionSiteProfileSummaryRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteProfileSummaryData]:
    summary = summarize_site_profile_context(
        payload.message,
        current_summary=payload.current_summary,
    )

    return ApiResponse(
        ok=True,
        data=OrionSiteProfileSummaryData(summary=summary),
        meta=ApiMeta(resource="admin.orion.site_profile", action="summarize"),
        error=None,
    )


@router.post("/intent", response_model=ApiResponse[OrionSiteProfileIntentData])
def post_orion_site_profile_intent(
    payload: OrionSiteProfileIntentRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteProfileIntentData]:
    intent = classify_site_profile_intent(
        payload.message,
        current_summary=payload.summary,
    )

    return ApiResponse(
        ok=True,
        data=OrionSiteProfileIntentData(intent=intent),
        meta=ApiMeta(resource="admin.orion.site_profile", action="summarize"),
        error=None,
    )


@router.post("/proposal", response_model=ApiResponse[OrionSiteProfileProposalData])
def post_orion_site_profile_proposal(
    payload: OrionSiteProfileProposalRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteProfileProposalData]:
    proposal = propose_site_profile_from_summary(payload.summary)

    return ApiResponse(
        ok=True,
        data=OrionSiteProfileProposalData(proposal=proposal),
        meta=ApiMeta(resource="admin.orion.site_profile", action="propose"),
        error=None,
    )


@router.post("/apply", response_model=ApiResponse[SiteProfileRead])
def post_orion_site_profile_apply(
    payload: OrionSiteProfileApplyRequest,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[SiteProfileRead]:
    profile = apply_site_profile_proposal(db, payload.proposal)

    return ApiResponse(
        ok=True,
        data=profile,
        meta=ApiMeta(resource="admin.orion.site_profile", action="apply"),
        error=None,
    )
