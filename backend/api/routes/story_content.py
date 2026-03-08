from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from api.db import get_db
from api.deps import require_admin
from api.services.story_content import load_story_items_db, save_story_items_db

router = APIRouter()


@router.get("/content/story")
def get_story(db: Session = Depends(get_db)):
    return load_story_items_db(db)


@router.post("/content/story")
async def save_story(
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
