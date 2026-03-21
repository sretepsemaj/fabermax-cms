from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.services.about_content import load_about_db, save_about_db

router = APIRouter()


@router.get("/about")
def get_about_admin(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return load_about_db(db)


@router.post("/about")
async def post_about_admin(
    request: Request,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(400, "Invalid JSON")

    save_about_db(db, data)
    return {"ok": True}
