from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.header_nav_settings import HeaderNavRead, HeaderNavUpdate
from app.services.header_nav_settings import read_header_nav, update_header_nav

router = APIRouter()


@router.get("/header-nav", response_model=HeaderNavRead)
def get_header_nav(
    db: Session = Depends(get_db),
    _: None = Depends(require_admin),
):
    return read_header_nav(db)


@router.put("/header-nav", response_model=HeaderNavRead)
def put_header_nav(
    payload: HeaderNavUpdate,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin),
):
    return update_header_nav(db, payload)
