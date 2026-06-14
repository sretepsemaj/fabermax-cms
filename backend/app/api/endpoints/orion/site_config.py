from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.core.logging import append_orion_runtime_event
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.orion import (
    OrionSiteApplyRequest,
    OrionSiteContextData,
    OrionSiteDecisionData,
    OrionSiteDecisionRequest,
    OrionSitePostProposalData,
    OrionSitePostProposalRequest,
)
from app.schemas.site_config import SiteConfigRead
from app.services.orion.site_config import (
    apply_site_config_proposal,
    decide_site_config_route,
    get_site_config_context,
    propose_site_config_post,
)

router = APIRouter()


@router.get("/context", response_model=ApiResponse[OrionSiteContextData])
def get_orion_site_context(
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteContextData]:
    context = get_site_config_context()

    return ApiResponse(
        ok=True,
        data=OrionSiteContextData(context=context),
        meta=ApiMeta(resource="admin.orion.site_config", action="context"),
        error=None,
    )


@router.post(
    "/decide",
    response_model=ApiResponse[OrionSiteDecisionData],
    response_model_exclude_none=True,
)
def post_orion_site_decide(
    payload: OrionSiteDecisionRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteDecisionData]:
    request_id = f"req_{uuid4().hex}"
    append_orion_runtime_event(
        domain="site_config",
        flow="setup",
        step="decide",
        layer="endpoint",
        event_type="decide.endpoint.request",
        request_id=request_id,
        workflow_id=payload.workflow_id,
        card_key=payload.card_key,
        input_data={
            "message": payload.message,
            "card_key": payload.card_key,
            "current_card_draft": payload.current_card_draft,
            "saved_card_values": payload.saved_card_values,
        },
        context={
            "route": "/orion/v1/site-config/decide",
            "method": "POST",
        },
        output_data={},
    )
    decision = decide_site_config_route(
        payload.message,
        current_draft=payload.current_draft,
        card_key=payload.card_key,
        current_card_draft=payload.current_card_draft,
        saved_card_values=payload.saved_card_values,
        request_id=request_id,
        workflow_id=payload.workflow_id,
    )

    return ApiResponse(
        ok=True,
        data=OrionSiteDecisionData(decision=decision),
        meta=ApiMeta(resource="admin.orion.site_config", action="decide"),
        error=None,
    )


@router.post("/post-proposal", response_model=ApiResponse[OrionSitePostProposalData])
def post_orion_site_post_proposal(
    payload: OrionSitePostProposalRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSitePostProposalData]:
    request_id = f"req_{uuid4().hex}"
    append_orion_runtime_event(
        domain="site_config",
        flow="setup",
        step="proposal",
        layer="endpoint",
        event_type="proposal.endpoint.request",
        request_id=request_id,
        workflow_id=payload.workflow_id,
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
            "route": "/orion/v1/site-config/post-proposal",
            "method": "POST",
        },
        output_data={},
    )
    summary, proposal = propose_site_config_post(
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
        data=OrionSitePostProposalData(summary=summary, proposal=proposal),
        meta=ApiMeta(resource="admin.orion.site_config", action="propose"),
        error=None,
    )


@router.post("/apply", response_model=ApiResponse[SiteConfigRead])
def post_orion_site_apply(
    payload: OrionSiteApplyRequest,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[SiteConfigRead]:
    site = apply_site_config_proposal(db, payload.proposal)

    return ApiResponse(
        ok=True,
        data=site,
        meta=ApiMeta(resource="admin.orion.site_config", action="apply"),
        error=None,
    )
