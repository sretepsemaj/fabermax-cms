from fastapi import APIRouter

from app.api.endpoints.public import (
    pages_content,
    site_settings,
    header_nav_settings,
    assets,
)

api_router = APIRouter()


api_router.include_router(assets.router, prefix="/assets", tags=["public_assets_view"])
api_router.include_router(site_settings.router, prefix="/content", tags=["public_site"])
api_router.include_router(
    header_nav_settings.router, prefix="/content", tags=["public_header_nav"]
)
api_router.include_router(pages_content.router, prefix="/content", tags=["public_pages"])
