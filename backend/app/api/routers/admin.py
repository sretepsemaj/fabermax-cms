from fastapi import APIRouter

from app.api.endpoints.admin import (
    admin_auth,
    cms_pages,
    custom_domain,
    export,
    footer,
    header_nav,
    i18n,
    media,
    menu,
    page_templates,
    site_config,
    site_profile,
    sites,
    slot_layouts,
)

api_router_admin = APIRouter(prefix="/admin/v1")

api_router_admin.include_router(
    admin_auth.router,
    prefix="/auth",
    tags=["admin:auth"],
)

api_router_admin.include_router(
    site_config.router,
    prefix="/site-config",
    tags=["admin:site_config"],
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
    media.router,
    prefix="/media",
    tags=["admin:media"],
)

api_router_admin.include_router(
    export.router,
    prefix="/export",
    tags=["admin:export"],
)

api_router_admin.include_router(
    custom_domain.router,
    prefix="/custom-domain",
    tags=["admin:custom_domain"],
)

api_router_admin.include_router(
    menu.router,
    prefix="/menu",
    tags=["admin:menu"],
)

api_router_admin.include_router(
    slot_layouts.router,
    prefix="/slot-layouts",
    tags=["admin:slot_layouts"],
)

api_router_admin.include_router(
    sites.router,
    prefix="/sites",
    tags=["admin:sites"],
)
