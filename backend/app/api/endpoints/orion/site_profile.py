from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.core.logging import append_orion_runtime_event
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.orion import (
    OrionSiteProfileContextData,
    OrionSiteProfileDecisionData,
    OrionSiteProfileDecisionRequest,
    OrionSiteProfileProposalData,
    OrionSiteProfileProposalRequest,
    OrionSiteProfileSavePostRequest,
)
from app.schemas.site_profile import SiteProfileRead
from app.services.orion.site_profile import (
    apply_site_profile_proposal,
    decide_site_profile_route,
    get_site_profile_context,
    propose_site_profile_post,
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


@router.post(
    "/decide",
    response_model=ApiResponse[OrionSiteProfileDecisionData],
    response_model_exclude_none=True,
)
def post_orion_site_profile_decide(
    payload: OrionSiteProfileDecisionRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteProfileDecisionData]:
    request_id = f"req_{uuid4().hex}"
    append_orion_runtime_event(
        domain="site_profile",
        flow="setup",
        step="decide",
        layer="endpoint",
        event_type="decide.endpoint.request",
        request_id=request_id,
        card_key=payload.card_key,
        input_data={
            "message": payload.message,
            "card_key": payload.card_key,
            "current_card_draft": payload.current_card_draft,
        },
        context={
            "route": "/orion/v1/site-profile/decide",
            "method": "POST",
        },
        output_data={},
    )
    decision = decide_site_profile_route(
        payload.message,
        current_draft=payload.current_draft,
        card_key=payload.card_key,
        current_card_draft=payload.current_card_draft,
        request_id=request_id,
        workflow_id=payload.workflow_id,
    )

    return ApiResponse(
        ok=True,
        data=OrionSiteProfileDecisionData(decision=decision),
        meta=ApiMeta(resource="admin.orion.site_profile", action="decide"),
        error=None,
    )

@router.post("/proposal", response_model=ApiResponse[OrionSiteProfileProposalData])
def post_orion_site_profile_proposal(
    payload: OrionSiteProfileProposalRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteProfileProposalData]:
    request_id = f"req_{uuid4().hex}"
    append_orion_runtime_event(
        domain="site_profile",
        flow="setup",
        step="proposal",
        layer="endpoint",
        event_type="proposal.endpoint.request",
        request_id=request_id,
        card_key=payload.card_key,
        input_data={
            "message": payload.message,
            "domain_key": payload.domain_key,
            "current_summary": payload.current_summary,
            "card_key": payload.card_key,
            "topic": payload.topic,
            "proposal_task": payload.proposal_task,
            "current_card_draft": payload.current_card_draft,
        },
        context={
            "route": "/orion/v1/site-profile/proposal",
            "method": "POST",
        },
        output_data={},
    )
    summary, proposal = propose_site_profile_post(
        admin_message=payload.message,
        current_summary=payload.current_summary,
        domain_key=payload.domain_key,
        card_key=payload.card_key,
        topic=payload.topic,
        proposal_task=payload.proposal_task,
        current_card_draft=payload.current_card_draft,
        request_id=request_id,
        workflow_id=payload.workflow_id,
    )

    return ApiResponse(
        ok=True,
        data=OrionSiteProfileProposalData(summary=summary, proposal=proposal),
        meta=ApiMeta(resource="admin.orion.site_profile", action="propose"),
        error=None,
    )



@router.post("/save-post", response_model=ApiResponse[SiteProfileRead])
def post_orion_site_profile_save_post(
    payload: OrionSiteProfileSavePostRequest,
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
