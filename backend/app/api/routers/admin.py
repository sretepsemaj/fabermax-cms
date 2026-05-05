from fastapi import APIRouter

from app.api.endpoints.admin import (
    admin_auth,
    assets,
    cms_pages,
    header_nav_settings,
    page_templates,
    site_settings,
)

api_router_admin = APIRouter(prefix="/admin/v1")

api_router_admin.include_router(
    admin_auth.router,
    prefix="/auth",
    tags=["admin:auth"],
)

api_router_admin.include_router(
    site_settings.router,
    prefix="/site",
    tags=["admin:site"],
)

api_router_admin.include_router(
    header_nav_settings.router,
    prefix="/header-nav",
    tags=["admin:header_nav"],
)

api_router_admin.include_router(
    cms_pages.router,
    prefix="/pages",
    tags=["admin:pages"],
)

api_router_admin.include_router(
    page_templates.router,
    prefix="/page-templates",
    tags=["admin:page_templates"],
)

api_router_admin.include_router(
    assets.router,
    prefix="/assets",
    tags=["admin:assets"],
)

