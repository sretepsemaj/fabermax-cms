from fastapi import APIRouter, Body, Depends
from sqlalchemy.orm import Session

from api.db import get_db
from api.deps import require_admin
from api.services.photos_images import delete_image_db, get_image_db, list_images_db, update_image_db

router = APIRouter()


@router.get("/images")
def list_images(db: Session = Depends(get_db)):
    return list_images_db(db)


@router.get("/images/{file_base}")
def get_image(file_base: str, _: None = Depends(require_admin), db: Session = Depends(get_db)):
    return get_image_db(db, file_base)


@router.delete("/images/{file_base}")
def delete_image(file_base: str, _: None = Depends(require_admin), db: Session = Depends(get_db)):
    return delete_image_db(db, file_base)


@router.patch("/images/{file_base}")
def patch_image(
    file_base: str,
    payload: dict = Body(...),
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return update_image_db(db, file_base, payload)
