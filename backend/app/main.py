import os
from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.endpoints.internal import picture_first_copies
from app.api.endpoints.internal import tls as internal_tls
from app.api.exception_handlers import register_exception_handlers
from app.api.routers.admin import api_router_admin
from app.api.routers.orion import api_router_orion
from app.api.routers.public import api_router_public, api_router_public_app
from app.api.static_media import SiteMediaFiles
from app.core.config import MEDIA_DIR, MEDIA_URL_PREFIX
from app.db import SessionLocal, init_db
from app.services.auth._config import admin_session_cookie_name
from app.services.media.access import may_view_site_media
from app.services.sites.demo_link import DEMO_COOKIE
from app.services.sites.queries import original_site_public_id


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(lifespan=lifespan)
register_exception_handlers(app)


MEDIA_DIR.mkdir(parents=True, exist_ok=True)
_original_site_public_id: str | None = None


def _legacy_media_site() -> str | None:
    # Cached once known: the original site's public id never changes.
    global _original_site_public_id
    if _original_site_public_id is None:
        with SessionLocal() as db:
            _original_site_public_id = original_site_public_id(db)
    return _original_site_public_id


def _may_view_media(site_public_id: str, cookies: Mapping[str, str]) -> bool:
    with SessionLocal() as db:
        return may_view_site_media(
            db, site_public_id, cookies.get(admin_session_cookie_name()) or "", demo_token=cookies.get(DEMO_COOKIE)
        )


app.mount(
    MEDIA_URL_PREFIX,
    SiteMediaFiles(
        directory=str(MEDIA_DIR),
        legacy_site_public_id=_legacy_media_site,
        may_view=_may_view_media,
    ),
    name="media",
)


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
app.include_router(api_router_public_app, prefix="/api")
app.include_router(api_router_admin, prefix="/api")
app.include_router(api_router_orion, prefix="/api")
app.include_router(internal_tls.router, prefix="/internal")
app.include_router(picture_first_copies.router, prefix="/internal")
