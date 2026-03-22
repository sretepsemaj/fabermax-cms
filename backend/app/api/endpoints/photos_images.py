from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.services.photos_images import (
    get_public_image_by_path_db,
    list_public_featured_images_db,
    list_public_images_db,
)

router = APIRouter()


@router.get("")
def list_images(db: Session = Depends(get_db)):
    return list_public_images_db(db)

# only features db entires for the main index.astor
@router.get("/featured")
def list_featured_images(
    limit: int = Query(12, ge=1, le=50),
    db: Session = Depends(get_db),
):
    return list_public_featured_images_db(db, limit=limit)


@router.get("/path/{section}/{category}/{slug}")
def get_public_image_by_path(section: str, category: str, slug: str, db: Session = Depends(get_db)):
    return get_public_image_by_path_db(db, section, category, slug)
