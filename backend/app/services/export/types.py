from __future__ import annotations

SUPPORTED_TEMPLATES = {"home", "content", "contact", "media"}
RESERVED_EXACT_PATHS = {"/media", "/_astro"}
RESERVED_PATH_PREFIXES = ("/admin", "/api", "/media/", "/_astro/")
GITHUB_PAGES_RECOMMENDED_MAX_BYTES = 1_000_000_000
GITHUB_PAGES_WARNING_BYTES = 800_000_000
