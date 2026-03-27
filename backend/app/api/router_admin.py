from fastapi import APIRouter

from app.api.endpoints.admin import (
    admin_auth, 
    about_content, 
    contact_content,
    photos_images, 
    photos_upload, 
    site_pages,
    site_content,
    story_content
)

api_router_admin = APIRouter()

api_router_admin.include_router(about_content.router, prefix="/admin/content", tags=["admin_content"])
api_router_admin.include_router(contact_content.router, prefix="/admin/content", tags=["admin_content"])
api_router_admin.include_router(site_pages.router, prefix="/admin/content", tags=["admin_content"])
api_router_admin.include_router(site_content.router, prefix="/admin/content", tags=["admin_content"])
api_router_admin.include_router(story_content.router, prefix="/admin/content", tags=["admin_content"])
api_router_admin.include_router(admin_auth.router, prefix="/admin/auth", tags=["admin_auth"])
api_router_admin.include_router(photos_upload.router, prefix="/admin/upload", tags=["admin_upload"])
api_router_admin.include_router(photos_images.router, prefix="/admin/images", tags=["admin_images"])
