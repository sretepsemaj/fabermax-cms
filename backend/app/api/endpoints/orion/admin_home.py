from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import require_admin
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.orion import (
    OrionAdminHomeContextData,
    OrionAdminHomeDecisionData,
    OrionAdminHomeDecisionRequest,
    OrionAdminHomePageContext,
)
from app.services.orion.admin_home import (
    admin_home_ui_context_for_model,
    decide_admin_home_route,
)

router = APIRouter()


@router.get("/context", response_model=ApiResponse[OrionAdminHomeContextData], name="admin.orion.admin_home:context")
def get_orion_admin_home_context(
    _: None = Depends(require_admin),
) -> ApiResponse[OrionAdminHomeContextData]:
    context = OrionAdminHomePageContext.model_validate(admin_home_ui_context_for_model())

    return ApiResponse(
        ok=True,
        data=OrionAdminHomeContextData(context=context),
        meta=ApiMeta(resource="admin.orion.admin_home", action="context"),
        error=None,
    )


@router.post("/decide", response_model=ApiResponse[OrionAdminHomeDecisionData], name="admin.orion.admin_home:decide")
def post_orion_admin_home_decide(
    payload: OrionAdminHomeDecisionRequest,
    _: None = Depends(require_admin),
) -> ApiResponse[OrionAdminHomeDecisionData]:
    decision = decide_admin_home_route(payload.message)

    return ApiResponse(
        ok=True,
        data=OrionAdminHomeDecisionData(decision=decision),
        meta=ApiMeta(resource="admin.orion.admin_home", action="decide"),
        error=None,
    )
