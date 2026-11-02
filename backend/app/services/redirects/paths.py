from __future__ import annotations

from urllib.parse import urlsplit


def site_path(url_or_path: str) -> str | None:
    """The path part of an address, as a site path: /earrings/piece, without a trailing slash.

    None for something that is not a usable path (a folder import's source,
    "..", an empty value).
    """
    raw = (url_or_path or "").strip()
    if not raw or raw.startswith("folder:"):
        return None
    path = urlsplit(raw).path or "/"
    if not path.startswith("/"):
        path = f"/{path}"
    segments = [segment for segment in path.split("/") if segment]
    if any(segment in {".", ".."} for segment in segments):
        return None
    return "/" + "/".join(segments)
