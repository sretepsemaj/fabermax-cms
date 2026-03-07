from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from api.deps import require_admin
from api.services.story_content import load_story_items, save_story_items

router = APIRouter()


@router.get("/content/story")
def get_story():
    return load_story_items()


@router.post("/content/story")
async def save_story(request: Request, _: None = Depends(require_admin)):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(400, "Invalid JSON")

    save_story_items(data)
    return {"ok": True}
