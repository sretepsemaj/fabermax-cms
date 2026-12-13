"""Exact import source identities, resolved only after images have stored slugs."""
from __future__ import annotations

import re
from html import escape, unescape
from typing import Any
from urllib.parse import urljoin, urlsplit, urlunsplit

from app.services.site_import.apply.specs import ApplySpec


def destinations(spec: ApplySpec, stored: dict[str, dict[str, Any]], documents: dict[str, str]) -> dict[str, str]:
    result = dict(spec.destinations)
    media = {item.key: item for item in spec.media}
    for old, key in spec.item_destinations.items():
        image = stored.get(key)
        item = media[key]
        if image and image.get("slug"):
            result[old] = f"/{item.collection}/{item.category}/{image['slug']}"
    for document in spec.documents:
        if document.key in documents:
            result[document.url] = documents[document.key]
    return result


def rewrite_links(value: Any, base: str, targets: dict[str, str], hosts: tuple[str, ...] | list[str] = ()) -> Any:
    same = {urlsplit(base).netloc.lower().removeprefix("www."), *(h.lower().removeprefix("www.") for h in hosts)}

    def href(old: str) -> str:
        url = urlsplit(urljoin(base, unescape(old)))
        absolute = urlunsplit((url.scheme, url.netloc, url.path, "", ""))
        target = targets.get(absolute)
        if target is None and url.netloc.lower().removeprefix("www.") in same:
            target = targets.get(url.path.rstrip("/") or "/")
        return urlunsplit(("", "", target, url.query, url.fragment)) if target else old

    if isinstance(value, dict):
        return {key: href(item) if key == "href" and isinstance(item, str) else rewrite_links(item, base, targets, hosts)
                for key, item in value.items()}
    if isinstance(value, list):
        return [rewrite_links(item, base, targets, hosts) for item in value]
    if isinstance(value, str):
        return re.sub(r'''href=(["'])(.*?)\1''', lambda m: 'href="' + escape(href(m[2]), quote=True) + '"', value)
    return value
