from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.cms_pages import CmsPageRead
from app.services.cms_pages import get_published_page_by_path, list_published_pages

router = APIRouter()


@router.get("/pages", response_model=list[CmsPageRead])
def get_pages(db: Session = Depends(get_db)):
    return list_published_pages(db)


@router.get("/pages/by-path", response_model=CmsPageRead)
def get_page_by_path(path: str, db: Session = Depends(get_db)):
    return get_published_page_by_path(db, path)
