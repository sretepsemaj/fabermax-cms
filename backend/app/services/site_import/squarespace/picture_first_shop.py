"""Picture First shop adaptation; the Classic product reader remains authoritative."""
from __future__ import annotations

import re
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit

from app.schemas.site_import import ImportBlock
from app.services.site_import.squarespace.products import (
    clean_collection_title,
    read_product,
)

_BANNER = re.compile(r"\s*[-–—]\s*CODE:", re.IGNORECASE)
_INLINE = {"a", "abbr", "b", "bdi", "bdo", "cite", "em", "i", "mark", "s",
           "small", "span", "strong", "sub", "sup", "time", "u", "wbr"}


class _BannerHTML(HTMLParser):
    """Cut a displayed suffix across inline nodes, not across paragraphs/pictures."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.text: list[tuple[int, str]] = []
        self.changed = False

    def flush(self) -> None:
        match = _BANNER.search("".join(text for _, text in self.text))
        if match:
            remaining = match.start()
            for index, text in self.text:
                self.parts[index] = escape(text[:remaining], quote=False)
                remaining = max(0, remaining - len(text))
            self.changed = True
        self.text = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag not in _INLINE:
            self.flush()
        self.parts.append(self.get_starttag_text() or "")

    def handle_endtag(self, tag: str) -> None:
        if tag not in _INLINE:
            self.flush()
        self.parts.append(f"</{tag}>")

    def handle_startendtag(self, tag: str, attrs) -> None:
        self.handle_starttag(tag, attrs)

    def handle_data(self, data: str) -> None:
        self.text.append((len(self.parts), data))
        self.parts.append(escape(data, quote=False))

    def handle_comment(self, data: str) -> None:
        self.parts.append(f"<!--{data}-->")


def clean_banner(value: str) -> str:
    """Clean import prose only; archived source and the Classic cleaner stay intact."""
    if "<" not in value:
        match = _BANNER.search(value)
        # The shared cleaner deliberately keeps an all-banner Classic title.
        if match and not value[:match.start()].strip():
            return ""
        return clean_collection_title(value) if match else value
    reader = _BannerHTML()
    reader.feed(value)
    reader.close()
    reader.flush()
    return "".join(reader.parts) if reader.changed else value


def product_blocks(data: dict, base: str) -> list[ImportBlock]:
    blocks = []
    for item in data.get("items") or []:
        product = read_product(item, base)
        photos = item.get("items") or []
        # Missing pictures deliberately reach asset preflight rather than disappearing.
        photo = next((photo for photo in photos if photo.get("assetUrl")), item)
        blocks.append(ImportBlock(
            type="image", image_url=product.image_urls[0] if product.image_urls else "",
            alt=photo.get("altText") or "", source_id=str(item.get("id") or ""),
            source_path=urlsplit(product.path).path,
            source_data={"product": True, "title": clean_banner(product.title),
                         "price": product.price,
                         "body": clean_banner(item.get("body") or item.get("excerpt") or "")},
        ))
    return blocks
