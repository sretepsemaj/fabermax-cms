from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.services.photos_images import (
    delete_image_db,
    get_image_db,
    list_images_db,
    save_image_multipart_db,
)

router = APIRouter()


@router.get("")
def list_images_admin(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return list_images_db(db)


@router.get("/{file_base}")
def get_image_admin(
    file_base: str,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return get_image_db(db, file_base)


@router.delete("/{file_base}")
def delete_image_admin(
    file_base: str,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return delete_image_db(db, file_base)


@router.post("/{file_base}/save")
async def save_image_admin(
    file_base: str,
    file: UploadFile | None = File(None),
    title: str | None = Form(None),
    description: str | None = Form(None),
    price: str | None = Form(None),
    category: str | None = Form(None),
    section: str | None = Form(None),
    tags: str | None = Form(None),
    materials: str | None = Form(None),
    isPublished: str | None = Form(None),
    isFeatured: str | None = Form(None),
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    raw: bytes | None = None
    content_type: str | None = None
    if file is not None:
        content_type = file.content_type
        raw = await file.read()

    payload: dict = {
        "title": title,
        "description": description,
        "price": price,
        "category": category,
        "section": section,
        "tags": tags,
        "materials": materials,
        "isPublished": isPublished,
        "isFeatured": isFeatured,
    }

    return save_image_multipart_db(
        db,
        file_base,
        payload=payload,
        raw=raw,
        content_type=content_type,
    )
