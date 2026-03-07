from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from api.deps import require_admin
from api.services.about_content import load_about, save_about

router = APIRouter()


@router.get("/content/about")
def get_about():
    return load_about()


@router.post("/content/about")
async def post_about(request: Request, _: None = Depends(require_admin)):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(400, "Invalid JSON")

    save_about(data)
    return {"ok": True}
