from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.services.story_content import load_story_items_db, save_story_items_db

router = APIRouter()


@router.get("/story")
def get_story_admin(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return load_story_items_db(db)


@router.post("/story")
async def post_story_admin(
    request: Request,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(400, "Invalid JSON")

    save_story_items_db(db, data)
    return {"ok": True}
