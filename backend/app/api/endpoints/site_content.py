from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.services.site_content import load_site

router = APIRouter()


@router.get("/site")
def get_site(db: Session = Depends(get_db)):
    return load_site(db, use_cache=True)
