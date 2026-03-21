from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.services.contact_content import load_contact_db, save_contact_db

router = APIRouter()


@router.get("/contact")
def get_contact_admin(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return load_contact_db(db)


@router.post("/contact")
async def post_contact_admin(
    request: Request,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(400, "Invalid JSON")

    save_contact_db(db, data)
    return {"ok": True}
