from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.site_settings import SiteSettingsRead, SiteSettingsUpdate
from app.services.site_settings import read_site_settings, update_site_settings

router = APIRouter()


@router.get("/site", response_model=SiteSettingsRead)
def get_site(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return read_site_settings(db)


@router.post("/site", response_model=SiteSettingsRead)
def post_site(
    payload: SiteSettingsUpdate,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return update_site_settings(db, payload)
