from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.header_nav_settings import HeaderNavRead
from app.services.header_nav_settings import read_header_nav

router = APIRouter()


@router.get("/header-nav", response_model=HeaderNavRead)
def get_header_nav(
    db: Session = Depends(get_db),
):
    return read_header_nav(db)
