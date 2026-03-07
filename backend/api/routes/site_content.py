from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from api.deps import require_admin
from api.services.site_content import load_site, save_site

router = APIRouter()


@router.get("/content/site")
def get_site():
    return load_site()


@router.post("/content/site")
async def post_site(request: Request, _: None = Depends(require_admin)):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(400, "Invalid JSON")

    save_site(data)
    return {"ok": True}
