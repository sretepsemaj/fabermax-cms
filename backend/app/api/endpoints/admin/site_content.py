from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.services.site_content import load_site, save_site

router = APIRouter()


@router.get("/site")
def get_site_admin(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return load_site(db, use_cache=False)


@router.post("/site")
async def post_site_admin(
    request: Request,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(400, "Invalid JSON")

    save_site(db, data)
    return {"ok": True}
