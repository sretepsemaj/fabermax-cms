"""Retain successful live preflight bytes for the writer, with per-call limits."""
from __future__ import annotations

from app.services.site_import.fetch import _MAX_BYTES, Fetcher, ImportFetchError


class AcquiredFetcher:
    def __init__(self, source: Fetcher) -> None:
        self.source = source
        self.files: dict[str, tuple[bytes, str | None]] = {}

    def get_text(self, url: str) -> str:
        return self.source.get_text(url)

    def get_file(self, url: str, *, max_bytes: int = _MAX_BYTES) -> tuple[bytes, str | None]:
        if url not in self.files:
            self.files[url] = self.source.get_file(url, max_bytes=max_bytes)
        result = self.files[url]
        if len(result[0]) > max_bytes:
            raise ImportFetchError(f"{url} exceeds the file size limit")
        return result
