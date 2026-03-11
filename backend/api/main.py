
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from pathlib import Path
import os

from api.routes.about_content import router as about_router
from api.routes.contact_content import router as contact_router
from api.routes.photos_images import router as images_router
from api.routes.photos_upload import router as upload_router
from api.routes.site_content import router as site_router
from api.routes.story_content import router as content_router
from api.routes.admin_auth import router as admin_auth_router
from api.db.init_db import init_db

app = FastAPI()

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
    allow_origin_regex=r"^http://(\d{1,3}(?:\.\d{1,3}){3}):3000$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload_router, prefix="/api")
app.include_router(images_router, prefix="/api")
app.include_router(admin_auth_router, prefix="/api")
app.include_router(content_router, prefix="/api")
app.include_router(contact_router, prefix="/api")
app.include_router(about_router, prefix="/api")
app.include_router(site_router, prefix="/api")
