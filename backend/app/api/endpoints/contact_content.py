from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.services.contact_content import load_contact_db

router = APIRouter()


@router.get("/contact")
def get_contact(db: Session = Depends(get_db)):
    return load_contact_db(db)
