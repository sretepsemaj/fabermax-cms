from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.services.about_content import load_about_db

router = APIRouter()


@router.get("/about")
def get_about(db: Session = Depends(get_db)):
    return load_about_db(db)
