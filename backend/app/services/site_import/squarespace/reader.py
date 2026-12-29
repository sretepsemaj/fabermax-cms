"""Read a public Squarespace site into a Picture First import plan."""
from __future__ import annotations

import json
from typing import Any
from urllib.parse import urlsplit

from app.schemas.site_import import ImportPlan
from app.services.site_import.fetch import Fetcher
from app.services.site_import.squarespace.picture_first import read_picture_first


def site_base_url(address: str) -> str:
    """https://example.com from example.com, https://www.example.com/about and the like."""
    text = address.strip()
    if "://" not in text:
        text = f"https://{text}"
    parts = urlsplit(text)
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise ValueError(f"Not a website address: {address}")
    return f"{parts.scheme}://{parts.netloc.lower()}"


def read_squarespace_site(address: str, fetcher: Fetcher, *, picture_first: bool = True) -> ImportPlan:
    """The keyword is accepted for older callers; it cannot select a different importer."""
    return read_picture_first(site_base_url(address), fetcher)


def _json(fetcher: Fetcher, base: str, path: str) -> dict[str, Any]:
    text = fetcher.get_text(f"{base}{path}?format=json")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("the page did not answer with Squarespace data; is this a Squarespace site?") from exc
    if isinstance(data, dict):
        return data
    raise ValueError("the page did not answer with Squarespace data")
