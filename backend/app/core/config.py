from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_DIR = PROJECT_ROOT / "data"


# Environment parsing helpers

def env_bool(name: str, default: bool) -> bool:
    raw = (os.getenv(name) or "").strip().lower()
    if raw in {"true", "1", "yes", "on"}:
        return True
    if raw in {"false", "0", "no", "off"}:
        return False
    return default


def env_int(name: str, default: int) -> int:
    try:
        return int((os.getenv(name, str(default)) or str(default)).strip())
    except ValueError:
        return default


def _resolve_data_dir() -> Path:
    return Path(os.getenv("DATA_DIR", str(DEFAULT_DATA_DIR))).resolve()


def _resolve_db_path(data_dir: Path) -> Path:
    return Path(os.getenv("DB_PATH", str(data_dir / "app.db"))).resolve()


def _resolve_database_url(db_path: Path) -> str:
    url = (os.getenv("DATABASE_URL") or "").strip()
    if url:
        return url
    return f"sqlite:///{db_path}"


def _resolve_media_url_prefix() -> str:
    return os.getenv("MEDIA_URL_PREFIX", "/media").strip() or "/media"


# Runtime paths and database

DATA_DIR = _resolve_data_dir()
DB_PATH = _resolve_db_path(DATA_DIR)
DATABASE_URL = _resolve_database_url(DB_PATH)


# Whether starting the backend or a script migrates the database. The live
# installation turns it off and migrates deliberately; see app/db/init_db.py.
MIGRATE_ON_START = (os.getenv("CMS_MIGRATE_ON_START") or "true").strip().lower() not in {"0", "false", "no", "off"}


# Sites

# Slug of the site used when a request does not name one; empty means the
# first site. See app/services/sites/queries.py.
DEFAULT_SITE_SLUG = (os.getenv("CMS_DEFAULT_SITE") or "").strip()

# Domains under which every site gets its own address, <slug>.<domain>. The
# address picks the site a request works on; see app/services/sites/hosts.py.
SITE_BASE_DOMAINS = tuple(
    domain.strip().lower().strip(".")
    for domain in (os.getenv("CMS_SITE_BASE_DOMAINS") or "cms.fabermax.com,localhost").split(",")
    if domain.strip()
)


# Media storage and URLs

MEDIA_URL_PREFIX = _resolve_media_url_prefix()
MEDIA_DIR = DATA_DIR / "media"

MAX_UPLOAD_SIZE_MB = env_int("MAX_UPLOAD_SIZE_MB", 10)
ALLOWED_IMAGE_FILE_TYPES = ["image/jpeg", "image/png", "image/webp"]
IMAGE_MAX_WIDTH = env_int("IMAGE_MAX_WIDTH", 1600)
IMAGE_THUMB_WIDTH = env_int("IMAGE_THUMB_WIDTH", 400)
IMAGE_WEBP_QUALITY = env_int("IMAGE_WEBP_QUALITY", 82)
MAX_FEATURED_MEDIA = env_int("MAX_FEATURED_MEDIA", 8)


# Content cache

CONTENT_CACHE_ENABLED = env_bool("CONTENT_CACHE_ENABLED", True)
CONTENT_CACHE_TTL_SECONDS = env_int("CONTENT_CACHE_TTL_SECONDS", 60)


# Orion model bridge

ORION_MODEL_ENABLED = env_bool("ORION_MODEL_ENABLED", False)
ORION_MODEL_PROVIDER = os.getenv("ORION_MODEL_PROVIDER", "openai").strip() or "openai"
ORION_MODEL_NAME = os.getenv("ORION_MODEL_NAME", "gpt-5.4-mini").strip() or "gpt-5.4-mini"
ORION_MODEL_MAX_OUTPUT_TOKENS = env_int("ORION_MODEL_MAX_OUTPUT_TOKENS", 1200)
ORION_MODEL_TIMEOUT_SECONDS = env_int("ORION_MODEL_TIMEOUT_SECONDS", 30)

# The section builder writes whole layouts: a stronger model, more room to
# answer and more time. See orion/workflows/section-builder.md.
ORION_SECTION_BUILDER_MODEL = os.getenv("ORION_SECTION_BUILDER_MODEL", "gpt-5.4").strip() or "gpt-5.4"
ORION_SECTION_BUILDER_MAX_OUTPUT_TOKENS = env_int("ORION_SECTION_BUILDER_MAX_OUTPUT_TOKENS", 16000)
ORION_SECTION_BUILDER_TIMEOUT_SECONDS = env_int("ORION_SECTION_BUILDER_TIMEOUT_SECONDS", 180)

# The import organizer arranges a whole imported site in one answer: the
# same strong model, more room and more time. See orion/workflows/import-organizer.md.
ORION_ORGANIZER_MODEL = os.getenv("ORION_ORGANIZER_MODEL", "gpt-5.4").strip() or "gpt-5.4"
ORION_ORGANIZER_MAX_OUTPUT_TOKENS = env_int("ORION_ORGANIZER_MAX_OUTPUT_TOKENS", 32000)
ORION_ORGANIZER_TIMEOUT_SECONDS = env_int("ORION_ORGANIZER_TIMEOUT_SECONDS", 420)

# The interpreter ("Ask Orion" in the page editor) answers one request on one
# page. See orion/workflows/interpreter.md.
ORION_INTERPRETER_MODEL = os.getenv("ORION_INTERPRETER_MODEL", "gpt-5.4").strip() or "gpt-5.4"
ORION_INTERPRETER_MAX_OUTPUT_TOKENS = env_int("ORION_INTERPRETER_MAX_OUTPUT_TOKENS", 12000)
ORION_INTERPRETER_TIMEOUT_SECONDS = env_int("ORION_INTERPRETER_TIMEOUT_SECONDS", 180)

# Keep the key backend-only. Do not expose this value to frontend responses or logs.
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
