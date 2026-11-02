from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin_user
from app.db import get_db
from app.models import AdminUser
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.site_stage import SiteStageRead, SiteStageUpdate
from app.services.sites.stage import set_site_stage

router = APIRouter()


@router.put(
    "/{slug}/stage",
    response_model=ApiResponse[SiteStageRead],
    summary="Mark a site as a customer, a demo or said no (FaberMax only)",
    name="admin.sites:update",
)
def put_site_stage(
    slug: str,
    payload: SiteStageUpdate,
    user: AdminUser = Depends(require_admin_user),
    db: Session = Depends(get_db),
) -> ApiResponse[SiteStageRead]:
    site = set_site_stage(db, user, slug, payload.stage)
    return ApiResponse(
        ok=True,
        data=SiteStageRead(slug=site.slug, stage=site.stage),
        meta=ApiMeta(resource="admin.sites", action="update"),
        error=None,
    )
