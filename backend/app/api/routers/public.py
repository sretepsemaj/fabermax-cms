from fastapi import APIRouter

from app.api.endpoints.public import (
    cms_pages,
    # manifest,
    footer,
    header_nav,
    media,
    site_config,
    site_profile,
)

api_router_public = APIRouter(prefix="/public/v1")

api_router_public.include_router(
    site_config.router,
    prefix="/site-config",
    tags=["public:site_config"],
)

api_router_public.include_router(
    site_profile.router,
    prefix="/site-profile",
    tags=["public:site_profile"],
)

api_router_public.include_router(
    header_nav.router,
    prefix="/header-nav",
    tags=["public:header_nav"],
)

api_router_public.include_router(
    footer.router,
    prefix="/footer",
    tags=["public:footer"],
)

api_router_public.include_router(
    cms_pages.router,
    prefix="/pages",
    tags=["public:pages"],
)

api_router_public.include_router(
    media.router,
    prefix="/media",
    tags=["public:media"],
)

# api_router_public.include_router(
#     manifest.router,
#     prefix="/manifest",
#     tags=["public:manifest"],
# )
