from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.orion import (
    OrionSiteProfileApplyRequest,
    OrionSiteProfileContextData,
    OrionSiteProfileDecisionData,
    OrionSiteProfileDecisionRequest,
    OrionSiteProfilePostProposalData,
    OrionSiteProfilePostProposalRequest,
    OrionSiteProfileProposalData,
    OrionSiteProfileProposalRequest,
)
from app.schemas.site_profile import SiteProfileRead
from app.services.orion.site_profile import (
    apply_site_profile_proposal,
    decide_site_profile_route,
    get_site_profile_context,
    propose_site_profile_post,
    propose_site_profile_from_summary,
)

router = APIRouter()


@router.get("/context", response_model=ApiResponse[OrionSiteProfileContextData])
def get_orion_site_profile_context(
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteProfileContextData]:
    context = get_site_profile_context()

    return ApiResponse(
        ok=True,
        data=OrionSiteProfileContextData(context=context),
        meta=ApiMeta(resource="admin.orion.site_profile", action="context"),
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
        card_key=payload.card_key,
        current_card_draft=payload.current_card_draft,
    )

    return ApiResponse(
        ok=True,
        data=OrionSiteProfileDecisionData(decision=decision),
        meta=ApiMeta(resource="admin.orion.site_profile", action="decide"),
        error=None,
    )

@router.post("/post-proposal", response_model=ApiResponse[OrionSiteProfilePostProposalData])
def post_orion_site_profile_post_proposal(
    payload: OrionSiteProfilePostProposalRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteProfilePostProposalData]:
    summary, proposal = propose_site_profile_post(
        admin_message=payload.message,
        current_summary=payload.current_summary,
        card_key=payload.card_key,
        current_card_draft=payload.current_card_draft,
    )

    return ApiResponse(
        ok=True,
        data=OrionSiteProfilePostProposalData(summary=summary, proposal=proposal),
        meta=ApiMeta(resource="admin.orion.site_profile", action="propose"),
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
