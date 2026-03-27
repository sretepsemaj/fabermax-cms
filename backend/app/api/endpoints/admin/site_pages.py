from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.services.site_pages import delete_page_admin, list_pages_admin, upsert_page_admin

router = APIRouter()


@router.get("/pages")
def get_pages_admin(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return list_pages_admin(db)


@router.post("/pages")
async def post_pages_admin(
    request: Request,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(400, "Invalid JSON")

    return upsert_page_admin(db, data)


@router.delete("/pages")
def delete_pages_admin(
    path: str,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return delete_page_admin(db, path)
