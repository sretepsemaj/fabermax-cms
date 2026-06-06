from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.orion import (
    OrionSiteApplyRequest,
    OrionSiteContextData,
    OrionSiteDecisionData,
    OrionSiteDecisionRequest,
    OrionSitePatchApplyRequest,
    OrionSitePatchProposalData,
    OrionSitePatchProposalRequest,
    OrionSiteSummaryData,
    OrionSiteSummaryRequest,
)
from app.schemas.site_config import SiteConfigRead
from app.services.orion.site_config import (
    apply_site_patch_proposal,
    apply_site_proposal,
    decide_site_route,
    get_page_context,
    propose_site_patch,
)
from app.services.orion.site_config.cards import summarize_site_card

router = APIRouter()


@router.get("/context", response_model=ApiResponse[OrionSiteContextData])
def get_orion_site_context(
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteContextData]:
    context = get_page_context()

    return ApiResponse(
        ok=True,
        data=OrionSiteContextData(context=context),
        meta=ApiMeta(resource="admin.orion.site_config", action="context"),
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
        meta=ApiMeta(resource="admin.orion.site_config", action="decide"),
        error=None,
    )


@router.post("/summary", response_model=ApiResponse[OrionSiteSummaryData])
def post_orion_site_summary(
    payload: OrionSiteSummaryRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionSiteSummaryData]:
    summary = summarize_site_card(
        payload.card_key or "branding",
        admin_message=payload.message,
        current_card_draft=payload.current_card_draft or payload.current_summary,
        context=get_page_context(),
    )

    return ApiResponse(
        ok=True,
        data=OrionSiteSummaryData(summary=summary),
        meta=ApiMeta(resource="admin.orion.site_config", action="summarize"),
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
        meta=ApiMeta(resource="admin.orion.site_config", action="propose"),
        error=None,
    )


@router.post("/patch/apply", response_model=ApiResponse[SiteConfigRead])
def post_orion_site_patch_apply(
    payload: OrionSitePatchApplyRequest,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[SiteConfigRead]:
    site = apply_site_patch_proposal(db, payload.patch)

    return ApiResponse(
        ok=True,
        data=site,
        meta=ApiMeta(resource="admin.orion.site_config", action="apply"),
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
        meta=ApiMeta(resource="admin.orion.site_config", action="apply"),
        error=None,
    )
