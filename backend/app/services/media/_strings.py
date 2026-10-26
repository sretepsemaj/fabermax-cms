from __future__ import annotations

from app.utils.slug import slugify as _slugify


def slugify(value: str) -> str:
    return _slugify(value, fallback="media")


def split_csv(value: str | None) -> list[str]:
    if not value:
        return []
    return [part.strip() for part in value.split(",") if part.strip()]


def csv_or_list(value: object) -> list[str]:
    if value is None:
        return []

    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]

    return split_csv(str(value))
