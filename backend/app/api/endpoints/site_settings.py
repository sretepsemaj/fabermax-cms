from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.site_settings import SiteSettingsRead
from app.services.site_settings import read_site_settings

router = APIRouter()


@router.get("/site", response_model=SiteSettingsRead)
def get_site(db: Session = Depends(get_db)):
    return read_site_settings(db)
