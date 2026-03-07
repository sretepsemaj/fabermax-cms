from fastapi import APIRouter, Depends, UploadFile, File, Form

from api.deps import require_admin
from api.services.photos_media import process_upload

router = APIRouter()


@router.post("/upload")
async def upload_image(
    _: None = Depends(require_admin),
    file: UploadFile = File(...),
    title: str | None = Form(None),
    description: str | None = Form(None),
    price: str | None = Form(None),
    category: str | None = Form(None),
    tags: str | None = Form(None),
    materials: str | None = Form(None),
    isPublished: str | None = Form(None),
    isFeatured: str | None = Form(None),
):
    raw = await file.read()
    is_published = (isPublished or "true").strip().lower() not in {"false", "0", "no", "off"}
    is_featured = (isFeatured or "false").strip().lower() in {"true", "1", "yes", "on"}
    return process_upload(
        content_type=file.content_type,
        raw=raw,
        title=title,
        description=description,
        price=price,
        category=category,
        tags=tags,
        materials=materials,
        is_published=is_published,
        is_featured=is_featured,
    )
