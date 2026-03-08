from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from api.db import get_db
from api.deps import require_admin
from api.services.about_content import load_about_db, save_about_db

router = APIRouter()


@router.get("/content/about")
def get_about(db: Session = Depends(get_db)):
    return load_about_db(db)


@router.post("/content/about")
async def post_about(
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
