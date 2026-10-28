"""Reading another site's pages over HTTP, politely, keeping a raw copy of each."""
from __future__ import annotations

import hashlib
import time
import urllib.request
from pathlib import Path
from typing import Protocol
from urllib.parse import urlsplit

USER_AGENT = "FaberMax site import (+https://cms.fabermax.com)"
# A pause between requests, so an import never looks like an attack.
_PAUSE_SECONDS = 0.5
_TIMEOUT_SECONDS = 30
_MAX_BYTES = 10 * 1024 * 1024


class ImportFetchError(RuntimeError):
    """The old site did not send a page the import needs."""


class Fetcher(Protocol):
    def get_text(self, url: str) -> str: ...

    def get_file(self, url: str) -> tuple[bytes, str | None]: ...


class HttpFetcher:
    """Fetches over HTTP(S) and saves each answer under `raw_dir`."""

    def __init__(self, raw_dir: Path, *, pause: float = _PAUSE_SECONDS) -> None:
        self.raw_dir = raw_dir
        self.pause = pause
        self._last = 0.0

    def get_text(self, url: str) -> str:
        body, _content_type = self._get(url)
        text = body.decode("utf-8", errors="replace")
        self._save(url, text)
        return text

    def get_file(self, url: str) -> tuple[bytes, str | None]:
        """An image or other file and its content type; files are not kept under raw/."""
        return self._get(url)

    def _get(self, url: str) -> tuple[bytes, str | None]:
        if urlsplit(url).scheme not in {"http", "https"}:
            raise ImportFetchError(f"Not a web address: {url}")
        wait = self._last + self.pause - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=_TIMEOUT_SECONDS) as response:
                body = response.read(_MAX_BYTES + 1)
                content_type = response.headers.get_content_type()
        except OSError as exc:
            raise ImportFetchError(f"Could not read {url}: {exc}") from exc
        finally:
            self._last = time.monotonic()
        if len(body) > _MAX_BYTES:
            raise ImportFetchError(f"{url} is larger than {_MAX_BYTES // (1024 * 1024)} MB")
        return body, content_type

    def _save(self, url: str, text: str) -> None:
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        name = hashlib.sha256(url.encode()).hexdigest()[:16]
        (self.raw_dir / f"{name}.txt").write_text(f"{url}\n{text}", encoding="utf-8")
