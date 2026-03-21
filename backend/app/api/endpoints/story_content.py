from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.services.story_content import load_story_items_db

router = APIRouter()


@router.get("/story")
def get_story(db: Session = Depends(get_db)):
    return load_story_items_db(db)
