from fastapi import APIRouter

from app.api.endpoints import (
    about_content,
    contact_content,
    site_pages,
    photos_images,
    site_content,
    story_content,
)

api_router = APIRouter()

api_router.include_router(about_content.router, prefix="/content", tags=["about"])
api_router.include_router(contact_content.router, prefix="/content", tags=["contact"])
api_router.include_router(site_pages.router, prefix="/content", tags=["pages"])
api_router.include_router(photos_images.router, prefix="/images", tags=["images"])
api_router.include_router(site_content.router, prefix="/content", tags=["site"])
api_router.include_router(story_content.router, prefix="/content", tags=["story"])
