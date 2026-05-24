from __future__ import annotations

import os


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
    except Exception:
        return default


CONTENT_CACHE_ENABLED = env_bool("CONTENT_CACHE_ENABLED", True)
CONTENT_CACHE_TTL_SECONDS = env_int("CONTENT_CACHE_TTL_SECONDS", 60)

DATA_DIR = os.getenv("DATA_DIR", "data")

MEDIA_URL_PREFIX = os.getenv("MEDIA_URL_PREFIX", "/media")

MAX_UPLOAD_SIZE_MB = env_int("MAX_UPLOAD_SIZE_MB", 10)

ALLOWED_IMAGE_FILE_TYPES = ["image/jpeg", "image/png", "image/webp"]

IMAGE_MAX_WIDTH = env_int("IMAGE_MAX_WIDTH", 1600)
IMAGE_THUMB_WIDTH = env_int("IMAGE_THUMB_WIDTH", 400)
IMAGE_WEBP_QUALITY = env_int("IMAGE_WEBP_QUALITY", 82)

MAX_FEATURED_ASSETS = env_int("MAX_FEATURED_ASSETS", 8)


# Orion system enviroment info
ORION_MODEL_ENABLED = env_bool("ORION_MODEL_ENABLED", False)
ORION_MODEL_PROVIDER = os.getenv("ORION_MODEL_PROVIDER", "openai").strip() or "openai"
ORION_MODEL_NAME = os.getenv("ORION_MODEL_NAME", "gpt-5.4-mini").strip() or "gpt-5.4-mini"
ORION_MODEL_MAX_OUTPUT_TOKENS = env_int("ORION_MODEL_MAX_OUTPUT_TOKENS", 1200)
ORION_MODEL_TIMEOUT_SECONDS = env_int("ORION_MODEL_TIMEOUT_SECONDS", 30)

# Keep the key backend-only. Do not expose this value to frontend responses or logs.
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
