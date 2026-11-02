from __future__ import annotations

from urllib.parse import quote

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.api.deps import request_host, request_scheme, require_admin_user
from app.db import get_db
from app.models import AdminUser
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.site_stage import (
    DemoLinkCreate,
    DemoLinkRead,
    SiteStageRead,
    SiteStageUpdate,
)
from app.services.sites.demo_link import create_demo_invite
from app.services.sites.hosts import site_address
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


@router.post(
    "/{slug}/demo-link",
    response_model=ApiResponse[DemoLinkRead],
    summary="Make a demo link for a Demo site's owner (FaberMax only)",
    name="admin.sites:create",
)
def post_demo_link(
    slug: str,
    payload: DemoLinkCreate,
    request: Request,
    user: AdminUser = Depends(require_admin_user),
    db: Session = Depends(get_db),
) -> ApiResponse[DemoLinkRead]:
    invite = create_demo_invite(db, user, slug, payload.email)
    address = site_address(request_host(request), invite.site.slug)
    url = (
        f"{request_scheme(request)}://{address}/admin/demo"
        f"?email={quote(invite.email, safe='')}&invite_token={quote(invite.token, safe='')}"
    )
    return ApiResponse(
        ok=True,
        data=DemoLinkRead(url=url, email=invite.email, expires_at=invite.expires_at),
        meta=ApiMeta(resource="admin.sites", action="create"),
        error=None,
    )
