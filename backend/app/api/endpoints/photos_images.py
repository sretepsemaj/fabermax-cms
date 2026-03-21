from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.services.photos_images import (
    get_public_image_by_path_db,
    list_public_images_db,
)

router = APIRouter()


@router.get("")
def list_images(db: Session = Depends(get_db)):
    return list_public_images_db(db)


@router.get("/path/{section}/{category}/{slug}")
def get_public_image_by_path(section: str, category: str, slug: str, db: Session = Depends(get_db)):
    return get_public_image_by_path_db(db, section, category, slug)
