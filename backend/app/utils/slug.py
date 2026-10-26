from __future__ import annotations

import re


def slugify(value: str, *, fallback: str) -> str:
    """Lowercase ASCII words joined by hyphens, or `fallback` when nothing is left."""
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = re.sub(r"-+", "-", value).strip("-")
    return value or fallback
