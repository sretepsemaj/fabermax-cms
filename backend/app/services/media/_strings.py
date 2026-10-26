from __future__ import annotations

from app.utils.slug import slugify as _slugify


def slugify(value: str) -> str:
    return _slugify(value, fallback="media")


def split_csv(value: str | None) -> list[str]:
    if not value:
        return []
    return [part.strip() for part in value.split(",") if part.strip()]

