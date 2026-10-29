from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import bind_admin_site
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.orion.section_builder import SectionBuildData, SectionBuildRequest
from app.services.orion.section_builder.admin import build_section_for_admin
from app.services.sites.access import SiteContext

router = APIRouter()


@router.post("/build", response_model=ApiResponse[SectionBuildData], name="admin.orion.section_builder:build")
def post_section_build(
    payload: SectionBuildRequest,
    context: SiteContext = Depends(bind_admin_site),
    db: Session = Depends(get_db),
) -> ApiResponse[SectionBuildData]:
    data = build_section_for_admin(db, payload, is_operator=context.role == "operator")
    return ApiResponse(ok=True, data=data, meta=ApiMeta(resource="admin.orion.section_builder", action="build"), error=None)
