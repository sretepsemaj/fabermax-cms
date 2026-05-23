# docker compose -f docker-compose.dev.yml up --build backend

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from pathlib import Path
import os

from app.api.routers.public import api_router_public
from app.api.routers.admin import api_router_admin
from app.api.routers.orion import api_router_orion
from app.api.errors import ApiException
from app.api.exception_handlers import api_exception_handler

from app.db import init_db

app = FastAPI()
app.add_exception_handler(ApiException, api_exception_handler)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.getenv("DATA_DIR", PROJECT_ROOT / "data")).resolve()
MEDIA_DIR = DATA_DIR / "media"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

app.mount("/media", StaticFiles(directory=str(MEDIA_DIR)), name="media")


@app.get("/health")
def health():
    return {"ok": True}


@app.on_event("startup")
def startup():
    init_db()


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
app.include_router(api_router_admin, prefix="/api")
app.include_router(api_router_orion, prefix="/api")
