from fastapi import APIRouter

from app.api.endpoints.orion import site, site_profile

api_router_orion = APIRouter(prefix="/orion/v1")

api_router_orion.include_router(
    site_profile.router,
    prefix="/site-profile",
    tags=["admin:orion"],
)

api_router_orion.include_router(
    site.router,
    prefix="/site",
    tags=["admin:orion"],
)
