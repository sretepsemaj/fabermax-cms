from __future__ import annotations

from pathlib import Path
from typing import Any

from app.core.config import MEDIA_DIR, MEDIA_URL_PREFIX


def media_url_to_export_path(
    media_url: str | None,
    *,
    media_root: Path = MEDIA_DIR,
    media_url_prefix: str = MEDIA_URL_PREFIX,
) -> Path | None:
    if not media_url:
        return None

    value = str(media_url).strip()
    prefix = media_url_prefix.rstrip("/") or "/media"
    if not value.startswith(f"{prefix}/"):
        return None

    root = media_root.resolve()
    relative = value[len(prefix) :].lstrip("/")
    path = (root / relative).resolve()

    try:
        path.relative_to(root)
    except ValueError:
        return None

    return path


def iter_media_urls(value: Any) -> set[str]:
    urls: set[str] = set()

    def visit(item: Any) -> None:
        if isinstance(item, str):
            clean = item.strip()
            if clean.startswith("/media/"):
                urls.add(clean)
            return
        if isinstance(item, dict):
            for child in item.values():
                visit(child)
            return
        if isinstance(item, list | tuple):
            for child in item:
                visit(child)

    visit(value)
    return urls


def existing_media_size(urls: set[str], *, media_root: Path = MEDIA_DIR) -> int:
    total = 0
    for url in urls:
        path = media_url_to_export_path(url, media_root=media_root)
        if path is not None and path.exists() and path.is_file():
            total += path.stat().st_size
    return total
