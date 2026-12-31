from fastapi import APIRouter

from app.api.endpoints.orion import (
    admin_home,
    help,
    interpreter,
    site_config,
    site_profile,
)

api_router_orion = APIRouter(prefix="/orion/v1")

api_router_orion.include_router(
    admin_home.router,
    prefix="/admin-home",
    tags=["admin:orion"],
)

api_router_orion.include_router(
    site_profile.router,
    prefix="/site-profile",
    tags=["admin:orion"],
)

api_router_orion.include_router(
    site_config.router,
    prefix="/site-config",
    tags=["admin:orion"],
)

api_router_orion.include_router(
    interpreter.router,
    prefix="/ask",
    tags=["admin:orion"],
)

api_router_orion.include_router(
    help.router,
    prefix="/help",
    tags=["admin:orion"],
)
