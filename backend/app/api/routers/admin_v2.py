from fastapi import APIRouter

from app.api.endpoints.admin import site_config

api_router_admin_v2 = APIRouter(prefix="/admin/v2")

api_router_admin_v2.include_router(
    site_config.router,
    prefix="/site-config",
    tags=["admin:site_config"],
)
