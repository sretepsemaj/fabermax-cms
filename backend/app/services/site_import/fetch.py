"""Reading another site's pages over HTTP, politely, keeping a raw copy of each."""
from __future__ import annotations

import hashlib
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Protocol
from urllib.parse import urlsplit

USER_AGENT = "FaberMax site import (+https://cms.fabermax.com)"
# A pause between requests, so an import never looks like an attack.
_PAUSE_SECONDS = 0.5
_TIMEOUT_SECONDS = 30
_MAX_BYTES = 10 * 1024 * 1024
# Scanned press articles run to 20 MB; GitHub Pages takes files up to 100 MB.
DOCUMENT_MAX_BYTES = 50 * 1024 * 1024
# A server error or a dropped connection is often momentary (Squarespace's image
# server answers 500 now and then): wait this long and try again, then give up.
_RETRY_WAITS = (2.0, 6.0)


class ImportFetchError(RuntimeError):
    """The old site did not send a page the import needs."""


class Fetcher(Protocol):
    def get_text(self, url: str) -> str: ...

    def get_file(self, url: str, *, max_bytes: int = _MAX_BYTES) -> tuple[bytes, str | None]: ...


class HttpFetcher:
    """Fetches over HTTP(S) and saves each answer under `raw_dir`."""

    def __init__(
        self, raw_dir: Path, *, pause: float = _PAUSE_SECONDS,
        retry_waits: tuple[float, ...] = _RETRY_WAITS, opener: urllib.request.OpenerDirector | None = None,
    ) -> None:
        self.raw_dir = raw_dir
        self.opener = opener
        self.pause = pause
        self.retry_waits = retry_waits
        self._last = 0.0

    def get_text(self, url: str) -> str:
        body, _content_type = self._get(url)
        text = body.decode("utf-8", errors="replace")
        self._save(url, text)
        return text

    def get_file(self, url: str, *, max_bytes: int = _MAX_BYTES) -> tuple[bytes, str | None]:
        """An image or other file and its content type; files are not kept under raw/."""
        return self._get(url, max_bytes)

    def _get(self, url: str, max_bytes: int = _MAX_BYTES) -> tuple[bytes, str | None]:
        if urlsplit(url).scheme not in {"http", "https"}:
            raise ImportFetchError(f"Not a web address: {url}")
        for wait in self.retry_waits:
            try:
                return self._get_once(url, max_bytes)
            except ImportFetchError as exc:
                if not _worth_retrying(exc.__cause__):
                    raise
            time.sleep(wait)
        return self._get_once(url, max_bytes)

    def _get_once(self, url: str, max_bytes: int = _MAX_BYTES) -> tuple[bytes, str | None]:
        wait = self._last + self.pause - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            open_url = self.opener.open if self.opener is not None else urllib.request.urlopen
            with open_url(request, timeout=_TIMEOUT_SECONDS) as response:
                body = response.read(max_bytes + 1)
                content_type = response.headers.get_content_type()
        except OSError as exc:
            raise ImportFetchError(f"Could not read {url}: {exc}") from exc
        finally:
            self._last = time.monotonic()
        if len(body) > max_bytes:
            raise ImportFetchError(f"{url} is larger than {max_bytes // (1024 * 1024)} MB")
        return body, content_type

    def _save(self, url: str, text: str) -> None:
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        name = hashlib.sha256(url.encode()).hexdigest()[:16]
        (self.raw_dir / f"{name}.txt").write_text(f"{url}\n{text}", encoding="utf-8")


def _worth_retrying(error: BaseException | None) -> bool:
    """A server error or a network failure; not a missing page (404) or a refusal (403)."""
    if isinstance(error, urllib.error.HTTPError):
        return error.code >= 500
    return isinstance(error, OSError)
