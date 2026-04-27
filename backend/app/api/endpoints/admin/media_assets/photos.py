from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.media_assets.photos import PhotoImageDeleteResponse, PhotoImageItem
from app.services.media_assets.photos import (
    delete_image_db,
    get_image_db,
    list_images_db,
    process_upload_db,
    save_image_multipart_db,
)

router = APIRouter()


@router.get("/", response_model=list[PhotoImageItem], summary="List admin photo images")
def list_images_admin(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    return list_images_db(db)


@router.get("/{file_base}", response_model=PhotoImageItem, summary="Get admin photo image")
def get_image_admin(
    file_base: str,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return get_image_db(db, file_base)


@router.post("/upload", response_model=PhotoImageItem, summary="Upload a photo")
async def upload_image(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
    file: UploadFile = File(...),
    section: str | None = Form(None),
    title: str | None = Form(None),
    description: str | None = Form(None),
    price: str | None = Form(None),
    category: str | None = Form(None),
    tags: str | None = Form(None),
    materials: str | None = Form(None),
    is_published: str | None = Form(None),
    is_featured: str | None = Form(None),
) -> dict[str, Any]:
    raw = await file.read()

    parsed_is_published = (is_published or "true").strip().lower() not in {
        "false",
        "0",
        "no",
        "off",
    }

    parsed_is_featured = (is_featured or "false").strip().lower() in {
        "true",
        "1",
        "yes",
        "on",
    }

    return process_upload_db(
        db,
        content_type=file.content_type,
        raw=raw,
        section=section,
        title=title,
        description=description,
        price=price,
        category=category,
        tags=tags,
        materials=materials,
        is_published=parsed_is_published,
        is_featured=parsed_is_featured,
    )


@router.post("/{file_base}/save", response_model=PhotoImageItem, summary="Save edited photo")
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
    is_published: str | None = Form(None),
    is_featured: str | None = Form(None),
    url_locked: str | None = Form(None),
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    raw: bytes | None = None
    content_type: str | None = None

    if file is not None:
        content_type = file.content_type
        raw = await file.read()

    payload: dict[str, Any] = {
        "title": title,
        "description": description,
        "price": price,
        "category": category,
        "section": section,
        "tags": tags,
        "materials": materials,
        "is_published": is_published,
        "is_featured": is_featured,
        "url_locked": url_locked,
    }

    return save_image_multipart_db(
        db,
        file_base,
        payload=payload,
        raw=raw,
        content_type=content_type,
    )


@router.delete("/{file_base}", response_model=PhotoImageDeleteResponse, summary="Delete photo")
def delete_image_admin(
    file_base: str,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return delete_image_db(db, file_base)