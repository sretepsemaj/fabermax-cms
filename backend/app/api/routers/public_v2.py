from fastapi import APIRouter

from app.api.endpoints.public import site_config

api_router_public_v2 = APIRouter(prefix="/public/v2")

api_router_public_v2.include_router(
    site_config.router,
    prefix="/site-config",
    tags=["public:site_config"],
)
