from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import bind_admin_site
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.orion.help import HelpData, HelpRequest
from app.services.orion.help import answer_help
from app.services.sites.access import SiteContext

router = APIRouter()


@router.post("/answer", response_model=ApiResponse[HelpData], name="admin.orion.help:ask")
def post_help_answer(
    payload: HelpRequest,
    context: SiteContext = Depends(bind_admin_site),
    db: Session = Depends(get_db),
) -> ApiResponse[HelpData]:
    # Ask Orion is open to operators for now, so only they are sent to it.
    answer = answer_help(db, payload.message, pathname=payload.pathname, can_ask_orion=context.role == "operator")
    return ApiResponse(ok=True, data=HelpData.model_validate(asdict(answer)), meta=ApiMeta(resource="admin.orion.help", action="ask"), error=None)
