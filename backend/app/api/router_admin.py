from fastapi import APIRouter

from app.api.endpoints.admin import (
    admin_auth, 
    page_templates,
    photos_images, 
    photos_upload, 
    site_settings,
    pages_content
)

api_router_admin = APIRouter()

api_router_admin.include_router(pages_content.router, prefix="/admin", tags=["admin_content"])
api_router_admin.include_router(page_templates.router, prefix="/admin", tags=["admin_content"])
api_router_admin.include_router(site_settings.router, prefix="/admin", tags=["admin_content"])
api_router_admin.include_router(admin_auth.router, prefix="/admin/auth", tags=["admin_auth"])
api_router_admin.include_router(photos_upload.router, prefix="/admin/upload", tags=["admin_upload"])
api_router_admin.include_router(photos_images.router, prefix="/admin/images", tags=["admin_images"])
