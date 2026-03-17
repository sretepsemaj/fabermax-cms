from fastapi import APIRouter, Body, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import require_admin
from app.services.photos_images import (
    delete_image_db,
    get_image_db,
    get_public_image_by_file_db,
    get_public_image_by_path_db,
    list_images_db,
    replace_image_bytes_db,
    update_image_db,
)

router = APIRouter()


@router.get("")
def list_images(db: Session = Depends(get_db)):
    return list_images_db(db)


@router.get("/public/path/{section}/{category}/{slug}")
def get_public_image_by_path(section: str, category: str, slug: str, db: Session = Depends(get_db)):
    return get_public_image_by_path_db(db, section, category, slug)


@router.get("/public/file/{file_base}")
def get_public_image_by_file(file_base: str, db: Session = Depends(get_db)):
    return get_public_image_by_file_db(db, file_base)


@router.get("/{file_base}")
def get_image(file_base: str, _: None = Depends(require_admin), db: Session = Depends(get_db)):
    return get_image_db(db, file_base)


@router.delete("/{file_base}")
def delete_image(file_base: str, _: None = Depends(require_admin), db: Session = Depends(get_db)):
    return delete_image_db(db, file_base)


@router.patch("/{file_base}")
def patch_image(
    file_base: str,
    payload: dict = Body(...),
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return update_image_db(db, file_base, payload)


@router.post("/{file_base}/replace")
async def replace_image(
    file_base: str,
    file: UploadFile = File(...),
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    raw = await file.read()
    return replace_image_bytes_db(db, file_base, content_type=file.content_type, raw=raw)
