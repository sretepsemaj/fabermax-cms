from __future__ import annotations

import os


_raw_cache_enabled = (os.getenv("CONTENT_CACHE_ENABLED") or "").strip().lower()
CONTENT_CACHE_ENABLED: bool = _raw_cache_enabled != "false"

try:
    CONTENT_CACHE_TTL_SECONDS: int = int(
        (os.getenv("CONTENT_CACHE_TTL_SECONDS", "60") or "60").strip()
    )
except Exception:
    CONTENT_CACHE_TTL_SECONDS = 60
