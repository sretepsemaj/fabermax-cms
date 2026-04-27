from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.media_assets.content import (
    ContentMediaListItem,
    ContentMediaUploadResponse,
)
from app.services.media_assets.content import (
    list_content_media_db,
    process_content_media_upload_db,
)

router = APIRouter()


@router.get("/content-media", response_model=list[ContentMediaListItem])
async def list_content_media(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
    limit: int = 24,
    offset: int = 0,
    q: str | None = None,
) -> list[dict[str, Any]]:
    return list_content_media_db(db, limit=limit, offset=offset, q=q)


@router.post("/content-media/upload", response_model=ContentMediaUploadResponse)
async def upload_content_media(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
    file: UploadFile = File(...),
    title: str | None = Form(None),
    description: str | None = Form(None),
) -> dict[str, Any]:
    raw = await file.read()

    return process_content_media_upload_db(
        db,
        content_type=file.content_type,
        filename=file.filename,
        raw=raw,
        title=title,
        description=description,
    )