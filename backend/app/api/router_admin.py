from fastapi import APIRouter

from app.api.endpoints.admin import (
    admin_auth,
    header_nav_settings,
    page_templates,
    site_settings,
    pages_content,
)
from app.api.endpoints.admin import assets

api_router_admin = APIRouter()

api_router_admin.include_router(
    pages_content.router, prefix="/admin", tags=["admin_pages"]
)
api_router_admin.include_router(
    page_templates.router, prefix="/admin", tags=["admin_page_template"]
)
api_router_admin.include_router(
    site_settings.router, prefix="/admin", tags=["admin_site"]
)
api_router_admin.include_router(
    header_nav_settings.router, prefix="/admin", tags=["admin_header_nav"]
)
api_router_admin.include_router(
    admin_auth.router, prefix="/admin/auth", tags=["admin_auth"]
)
api_router_admin.include_router(
    assets.router, prefix="/admin/assets", tags=["admin_assets"]
)