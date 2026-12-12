from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import request_host
from app.db import get_db
from app.models import CmsPage, SiteConfig
from app.schemas.picture_first_copies import (
    CopyPath,
    CopyRead,
    CopyWrite,
    PictureFirstPagesRead,
)
from app.services.cms_pages._serializers import serialize_page_row
from app.services.picture_first_copies import read_copy, save_copy
from app.services.sites.hosts import is_served_address, resolve_site_for_host

# Server-to-server only: /internal is not forwarded by the internet proxy.
router = APIRouter()


def copy_site(request: Request, db: Session = Depends(get_db)) -> int:
    host = request_host(request)
    # Do not permit the public resolver's intentional default-site fallback here.
    if not is_served_address(db, host):
        raise HTTPException(status_code=404)
    site = resolve_site_for_host(db, host)
    if site is None:
        raise HTTPException(status_code=404)
    config = db.scalar(select(SiteConfig).where(SiteConfig.site_id == site.id))
    if config is None or config.identity_json.get("page_design") != "picture_first":
        raise HTTPException(status_code=404)
    return site.id


@router.get("/picture-first/pages", response_model=PictureFirstPagesRead, include_in_schema=False)
def get_pages(query: Annotated[CopyPath, Query()], site_id: int = Depends(copy_site), db: Session = Depends(get_db)):
    # Public lists intentionally omit drafts. Report only whether this requested
    # address is reserved, never draft IDs, titles, navigation or content.
    unpublished = db.scalar(select(CmsPage.id).where(
        CmsPage.site_id == site_id, CmsPage.path == query.path, CmsPage.published.is_(False),
    )) is not None
    pages = db.scalars(select(CmsPage).where(
        CmsPage.site_id == site_id, CmsPage.published.is_(True),
    ).order_by(CmsPage.nav_order.asc().nulls_first(), CmsPage.path.asc())).all()
    return {"items": [serialize_page_row(page) for page in pages], "unpublished": unpublished}


@router.put("/picture-first/copies", response_model=CopyRead, include_in_schema=False)
def put_copy(body: CopyWrite, site_id: int = Depends(copy_site), db: Session = Depends(get_db)):
    row = save_copy(db, site_id=site_id, path=body.path, html=body.html)
    db.commit()
    return row


@router.get("/picture-first/copies", response_model=CopyRead, include_in_schema=False)
def get_copy(query: Annotated[CopyPath, Query()], site_id: int = Depends(copy_site), db: Session = Depends(get_db)):
    row = read_copy(db, site_id=site_id, path=query.path)
    if row is None:
        raise HTTPException(status_code=404)
    return row
