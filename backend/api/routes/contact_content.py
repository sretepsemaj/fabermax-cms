from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from api.deps import require_admin
from api.services.contact_content import load_contact, save_contact

router = APIRouter()


@router.get("/content/contact")
def get_contact():
    return load_contact()


@router.post("/content/contact")
async def post_contact(request: Request, _: None = Depends(require_admin)):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(400, "Invalid JSON")

    save_contact(data)
    return {"ok": True}
