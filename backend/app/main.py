import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.errors import ApiException
from app.api.exception_handlers import api_exception_handler
from app.api.routers.admin import api_router_admin
from app.api.routers.admin_v2 import api_router_admin_v2
from app.api.routers.orion import api_router_orion
from app.api.routers.public import api_router_public
from app.api.routers.public_v2 import api_router_public_v2
from app.core.config import MEDIA_DIR, MEDIA_URL_PREFIX
from app.db import init_db


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(lifespan=lifespan)
app.add_exception_handler(ApiException, api_exception_handler)


MEDIA_DIR.mkdir(parents=True, exist_ok=True)
app.mount(MEDIA_URL_PREFIX, StaticFiles(directory=str(MEDIA_DIR)), name="media")


@app.get("/health")
def health():
    return {"ok": True}


cors_origins_raw = os.getenv("CORS_ORIGINS", "")
cors_origins = [o.strip() for o in cors_origins_raw.split(",") if o.strip()]
if not cors_origins:
    cors_origins = ["http://localhost:3000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_origin_regex=r"^http://(\d{1,3}(?:\.\d{1,3}){3})(?::\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router_public, prefix="/api")
app.include_router(api_router_public_v2, prefix="/api")
app.include_router(api_router_admin, prefix="/api")
app.include_router(api_router_admin_v2, prefix="/api")
app.include_router(api_router_orion, prefix="/api")
