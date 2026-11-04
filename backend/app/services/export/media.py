from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from app.core.config import MEDIA_DIR, MEDIA_URL_PREFIX
from app.schemas.export import ExportIssue
from app.services.media.images.sizes import ensure_size, size_urls


def media_url_to_export_path(
    media_url: str | None,
    *,
    media_root: Path = MEDIA_DIR,
    media_url_prefix: str = MEDIA_URL_PREFIX,
) -> Path | None:
    if not media_url:
        return None

    value = urlsplit(str(media_url).strip()).path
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


def media_url_to_export_public_path(
    media_url: str,
    *,
    public_root: Path,
    media_url_prefix: str = MEDIA_URL_PREFIX,
) -> Path | None:
    media_url = urlsplit(media_url).path
    prefix = media_url_prefix.rstrip("/") or "/media"
    if not media_url.startswith(f"{prefix}/"):
        return None

    relative = media_url.lstrip("/")
    root = public_root.resolve()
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


def copy_media_urls(
    urls: set[str],
    *,
    public_root: Path,
    media_root: Path = MEDIA_DIR,
) -> list[ExportIssue]:
    issues: list[ExportIssue] = []
    for url in sorted(urls):
        source = media_url_to_export_path(url, media_root=media_root)
        target = media_url_to_export_public_path(url, public_root=public_root)
        if source is None or target is None or not source.exists() or not source.is_file():
            issues.append(
                ExportIssue(
                    code="EXPORT_MEDIA_COPY_MISSING",
                    severity="error",
                    message="A media file referenced by the export snapshot could not be copied.",
                    location=url,
                    details={"source_path": str(source) if source else None},
                )
            )
            continue

        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        _copy_sizes(url, public_root=public_root, media_root=media_root)
    return issues


def _copy_sizes(url: str, *, public_root: Path, media_root: Path) -> None:
    """A picture's smaller sizes go with it; the pages list them in srcset."""
    for size_url in size_urls(url):
        source = media_url_to_export_path(size_url, media_root=media_root)
        target = media_url_to_export_public_path(size_url, public_root=public_root)
        if source is None or target is None or not ensure_size(source):
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
