from fastapi import APIRouter

from app.api.endpoints import (
    pages_content,
    photos_images,
    site_settings,
    header_nav_settings,
)

api_router = APIRouter()

api_router.include_router(pages_content.router, prefix="/content", tags=["pages"])
api_router.include_router(photos_images.router, prefix="/images", tags=["images"])
api_router.include_router(site_settings.router, prefix="/content", tags=["site"])
api_router.include_router(header_nav_settings.router, prefix="/content", tags=["header_nav"])
