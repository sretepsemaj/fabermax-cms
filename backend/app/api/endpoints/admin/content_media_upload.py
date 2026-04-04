from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.media_assets import ContentMediaListItem, ContentMediaUploadResponse
from app.services.content_media_uploads import list_content_media_db, process_content_media_upload_db

router = APIRouter()


@router.get("/content-media")
async def list_content_media(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
    limit: int = 24,
    offset: int = 0,
    q: str | None = None,
) -> list[ContentMediaListItem]:
    assets = list_content_media_db(db, limit=limit, offset=offset, q=q)
    return [
        ContentMediaListItem(
            id=asset.id,
            file_key=asset.file_key,
            section=asset.section,
            asset_type=asset.asset_type,
            title=asset.title,
            description=asset.description,
            webp_path=asset.webp_path,
            thumb_path=asset.thumb_path,
            slug=asset.slug,
            canonical_path=asset.canonical_path,
            is_published=asset.is_published,
            created_at=asset.created_at,
        )
        for asset in assets
    ]


@router.post("/content-media/upload")
async def upload_content_media(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
    file: UploadFile = File(...),
    title: str | None = Form(None),
    description: str | None = Form(None),
) -> ContentMediaUploadResponse:
    raw = await file.read()
    asset = process_content_media_upload_db(
        db,
        content_type=file.content_type,
        filename=file.filename,
        raw=raw,
        title=title,
        description=description,
    )

    return ContentMediaUploadResponse(
        id=asset.id,
        file_key=asset.file_key,
        section=asset.section,
        asset_type=asset.asset_type,
        title=asset.title,
        description=asset.description,
        webp_path=asset.webp_path,
        thumb_path=asset.thumb_path,
        slug=asset.slug,
        canonical_path=asset.canonical_path,
        is_published=asset.is_published,
    )
