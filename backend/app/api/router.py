from fastapi import APIRouter

from app.api.endpoints.public import (
    pages_content,
    site_settings,
    header_nav_settings,
)
from app.api.endpoints.public.media_assets import photos

api_router = APIRouter()

api_router.include_router(pages_content.router, prefix="/content", tags=["public_pages"])
api_router.include_router(photos.router, prefix="/photos", tags=["public_images"])
api_router.include_router(site_settings.router, prefix="/content", tags=["public_site"])
api_router.include_router(
    header_nav_settings.router, prefix="/content", tags=["public_header_nav"]
)
