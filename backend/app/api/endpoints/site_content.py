from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.db import get_db
from app.api.deps import require_admin
from app.services.site_content import load_site_db, save_site_db

router = APIRouter()


@router.get("/site")
def get_site(db: Session = Depends(get_db)):
    return load_site_db(db)


@router.post("/site")
async def post_site(
    request: Request,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(400, "Invalid JSON")

    save_site_db(db, data)
    return {"ok": True}
