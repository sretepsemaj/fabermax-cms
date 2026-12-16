"""A page's HTML as plain content: headings, paragraphs, images, links, contact details.

Builders wrap content in layers of markup and scripts; only what a visitor
reads is kept. Scripts, styles and forms are skipped, so a form's settings
never end up as page text.
"""
from __future__ import annotations

import re
from html.parser import HTMLParser
from typing import Literal

from app.schemas.site_import import ImportBlock, ImportLink

_SKIPPED = {"script", "style", "noscript", "form", "template", "svg", "button"}
_HEADINGS = {"h1", "h2", "h3", "h4"}
_BREAKS = {"p", "li", "div", "section", "figure", "blockquote", *_HEADINGS}
_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
# North American and international numbers as people write them: 505-920-9307, (505) 920 9307, +1 505...
_PHONE = re.compile(r"(?<![\w.])(?:\+\d{1,3}[\s.-]?)?(?:\(\d{3}\)|\d{3})[\s.-]?\d{3}[\s.-]?\d{4}(?![\w])")


class _Reader(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[ImportBlock] = []
        self.links: list[ImportLink] = []
        self._skip = 0
        self._text: list[str] = []
        self._kind: Literal["heading", "paragraph"] = "paragraph"
        self._href: str | None = None
        self._link_text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in _SKIPPED:
            self._skip += 1
            return
        if self._skip:
            return
        values = {name: value or "" for name, value in attrs}
        if tag in _BREAKS:
            self._flush()
            self._kind = "heading" if tag in _HEADINGS else "paragraph"
        elif tag == "br":
            self._text.append(" ")
        elif tag == "img":
            # Builders load images lazily: the real address is often in data-src.
            url = values.get("data-src") or values.get("data-image") or values.get("src") or ""
            if url.startswith(("http://", "https://")):
                self._flush()
                self.blocks.append(ImportBlock(type="image", image_url=url, alt=values.get("alt", "").strip()))
        elif tag == "a":
            self._href = values.get("href", "")
            self._link_text = []

    def handle_endtag(self, tag: str) -> None:
        if tag in _SKIPPED:
            self._skip = max(self._skip - 1, 0)
            return
        if self._skip:
            return
        if tag == "a" and self._href is not None:
            text = " ".join("".join(self._link_text).split())
            if text and self._href and not self._href.startswith(("#", "javascript:")):
                self.links.append(ImportLink(text=text, href=self._href))
            self._href = None
        if tag in _BREAKS:
            self._flush()

    def handle_data(self, data: str) -> None:
        if self._skip:
            return
        self._text.append(data)
        if self._href is not None:
            self._link_text.append(data)

    def _flush(self) -> None:
        text = " ".join("".join(self._text).split())
        if text:
            self.blocks.append(ImportBlock(type=self._kind, text=text))
        self._text = []
        self._kind = "paragraph"


def read_blocks(html: str) -> tuple[list[ImportBlock], list[ImportLink]]:
    """The page's content blocks in reading order, and its links."""
    reader = _Reader()
    reader.feed(html)
    reader.close()
    reader._flush()
    return reader.blocks, reader.links


def find_emails(blocks: list[ImportBlock], links: list[ImportLink]) -> list[str]:
    found = [link.href.removeprefix("mailto:").split("?", 1)[0] for link in links if link.href.startswith("mailto:")]
    for block in blocks:
        found.extend(_EMAIL.findall(block.text))
    return list(dict.fromkeys(email.lower() for email in found))


def find_phones(blocks: list[ImportBlock]) -> list[str]:
    found = [match.group(0).strip() for block in blocks for match in _PHONE.finditer(block.text)]
    return list(dict.fromkeys(found))
