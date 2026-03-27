from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.services.site_pages import load_page_public

router = APIRouter()


@router.get("/page")
def get_page(path: str, db: Session = Depends(get_db)):
    return load_page_public(db, path)
