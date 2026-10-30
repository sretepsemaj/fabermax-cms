from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import bind_admin_site
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.orion.interpreter import PageAskData, PageAskRequest
from app.services.orion.interpreter.admin import ask_about_page_for_admin
from app.services.sites.access import SiteContext

router = APIRouter()


@router.post("/page", response_model=ApiResponse[PageAskData], name="admin.orion.interpreter:ask")
def post_ask_about_page(
    payload: PageAskRequest,
    context: SiteContext = Depends(bind_admin_site),
    db: Session = Depends(get_db),
) -> ApiResponse[PageAskData]:
    data = ask_about_page_for_admin(db, payload, is_operator=context.role == "operator")
    return ApiResponse(ok=True, data=data, meta=ApiMeta(resource="admin.orion.interpreter", action="ask"), error=None)
