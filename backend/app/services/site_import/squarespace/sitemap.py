"""The addresses a Squarespace site lists in its sitemap.xml."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from urllib.parse import urlsplit

_NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def sitemap_paths(xml_text: str) -> list[str]:
    """Each listed page's path, such as /about or /earrings/onyx-black-3-inches, in sitemap order."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        raise ValueError("its sitemap.xml is not a sitemap") from exc
    paths = []
    for loc in root.findall("s:url/s:loc", _NS):
        path = urlsplit((loc.text or "").strip()).path.rstrip("/") or "/"
        paths.append(path)
    return list(dict.fromkeys(paths))
