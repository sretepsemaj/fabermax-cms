from fastapi import APIRouter

from app.api.endpoints.admin import (
    admin_auth,
    assets,
    cms_pages,
    footer,
    header_nav,
    i18n,
    page_templates,
    site,
    site_profile,
)

api_router_admin = APIRouter(prefix="/admin/v1")

api_router_admin.include_router(
    admin_auth.router,
    prefix="/auth",
    tags=["admin:auth"],
)

api_router_admin.include_router(
    site.router,
    prefix="/site",
    tags=["admin:site"],
)

api_router_admin.include_router(
    site_profile.router,
    prefix="/site-profile",
    tags=["admin:site_profile"],
)

api_router_admin.include_router(
    i18n.router,
    prefix="/i18n",
    tags=["admin:i18n"],
)

api_router_admin.include_router(
    header_nav.router,
    prefix="/header-nav",
    tags=["admin:header_nav"],
)

api_router_admin.include_router(
    footer.router,
    prefix="/footer",
    tags=["admin:footer"],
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
