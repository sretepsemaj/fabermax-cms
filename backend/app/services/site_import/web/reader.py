"""Extract readable main content and original metadata, never executable HTML."""
from __future__ import annotations

import hashlib
import html
from html.parser import HTMLParser
from urllib.parse import urljoin

from app.services.site_import.html_blocks import read_blocks

_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
_SKIP = {"nav", "footer", "aside", "script", "style", "form", "iframe", "noscript", "template", "svg", "button"}


class MainReader(HTMLParser):
    def __init__(self, url: str) -> None:
        super().__init__(convert_charrefs=True)
        self.url = url
        self.title = ""
        self.meta: dict[str, str] = {}
        self.canonical = ""
        self.headings: list[dict[str, str]] = []
        self.features: list[dict[str, str]] = []
        self.parts: list[str] = []
        self.found = False
        self.done = False
        self.stack: list[tuple[str, bool]] = []
        self._title = False
        self._heading: tuple[str, list[str]] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {k: v or "" for k, v in attrs}
        if tag == "title":
            self._title = True
        if tag == "meta":
            self.meta[values.get("name") or values.get("property") or ""] = values.get("content", "")
        if tag == "link" and values.get("rel") == "canonical":
            self.canonical = values.get("href", "")
        if tag in {"h1", "h2", "h3"}:
            self._heading = (tag, [])
        if not self.found and (tag == "main" or values.get("role") == "main"):
            self.found = True
        if not self.found or self.done:
            return
        skip = tag in _SKIP or bool(self.stack and self.stack[-1][1])
        if tag in {"form", "iframe", "video", "audio"}:
            self.features.append({"type": tag, "source": values.get("data-src") or values.get("data-lazy-src") or values.get("src", ""),
                                  "action": values.get("action", "")})
        if tag not in _VOID:
            self.stack.append((tag, skip))
        if skip:
            return
        if tag == "img":
            src = values.get("data-src") or values.get("data-lazy-src") or values.get("src", "")
            self.parts.append(f'<img src="{html.escape(urljoin(self.url, src), quote=True)}" alt="{html.escape(values.get("alt", ""), quote=True)}">')
        else:
            self.parts.append(self.get_starttag_text() or "")

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._title = False
        if self._heading and self._heading[0] == tag:
            self.headings.append({"tag": tag, "text": " ".join("".join(self._heading[1]).split())})
            self._heading = None
        if not self.stack or tag in _VOID:
            return
        # Pop through malformed nesting rather than accidentally capture a footer.
        found = next((i for i in range(len(self.stack) - 1, -1, -1) if self.stack[i][0] == tag), None)
        if found is None:
            return
        skip = self.stack[-1][1]
        del self.stack[found:]
        if not skip:
            self.parts.append(f"</{tag}>")
        if not self.stack:
            self.done = True

    def handle_data(self, data: str) -> None:
        if self._title:
            self.title += data
        if self._heading:
            self._heading[1].append(data)
        if self.stack and not self.stack[-1][1]:
            self.parts.append(html.escape(data))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in _VOID:
            self.handle_endtag(tag)


def read_page(source: str, url: str) -> dict:
    reader = MainReader(url)
    reader.feed(source)
    reader.close()
    blocks, links = read_blocks("".join(reader.parts))
    return {
        "source_url": url, "source_sha256": hashlib.sha256(source.encode()).hexdigest(),
        "title": reader.title.strip(), "description": reader.meta.get("description", ""),
        "canonical": reader.canonical, "metadata": reader.meta, "headings": reader.headings,
        "main_found": reader.found, "features": reader.features,
        "blocks": [{"id": f"b{index}", **block.model_dump()} for index, block in enumerate(blocks, start=1)],
        "links": [{"text": link.text, "href": urljoin(url, link.href)} for link in links],
    }
