"""Picture First HTML extraction, separate from the Classic plain-text reader."""
from __future__ import annotations

from html import escape
from html.parser import HTMLParser
from urllib.parse import urljoin

from app.schemas.site_import import ImportBlock, ImportLink

_BREAKS = {"p", "div", "section", "li", "blockquote", "figure", "h1", "h2", "h3", "h4", "h5", "h6"}
_SKIP = {"script", "style", "template", "noscript", "form", "button", "svg"}
_VOID = {"img", "input", "br", "hr", "meta", "link", "source", "embed"}
_INLINE = {"a", "strong", "em", "b", "i", "u", "sup", "sub"}
_SUPPORTED = {"html", "image", "gallery", "markdown", "form", "spacer", "text"}


class FidelityHTML(HTMLParser):
    def __init__(self, base: str) -> None:
        super().__init__(convert_charrefs=True)
        self.base = base
        self.blocks: list[ImportBlock] = []
        self.links: list[ImportLink] = []
        self.omissions: list[dict[str, str]] = []
        self.stack: list[tuple[str, bool, bool]] = []
        self.text: list[str] = []
        self.markup: list[str] = []
        self.kind = "paragraph"
        self.href = ""
        self.link_words: list[str] = []

    def flush(self) -> None:
        text = " ".join("".join(self.text).split())
        if text:
            self.blocks.append(ImportBlock(type="heading" if self.kind == "heading" else "paragraph",
                                           text=text, html="".join(self.markup).strip()))
        self.text, self.markup = [], []
        self.kind = "paragraph"

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        skipped = any(s for _, s, _ in self.stack)
        reported = any(r for _, _, r in self.stack)
        reason = "form" if tag == "form" else ""
        for cls in (values.get("class") or "").split():
            if cls == "sqs-block-form":
                reason = "form"
            elif cls.startswith("sqs-block-") and cls.removeprefix("sqs-block-") not in _SUPPORTED:
                reason = cls.removeprefix("sqs-block-")
        if tag in {"iframe", "video", "audio", "object", "embed", "table"}:
            reason = reason or tag
        if reason and not reported and not skipped:
            self.omissions.append({"reason": f"not moved: {reason}",
                                   "part": values.get("id") or f"{tag}-{len(self.omissions) + 1}"})
        if tag not in _VOID:
            self.stack.append((tag, skipped or tag in _SKIP, reported or bool(reason)))
        if skipped or tag in _SKIP:
            self.flush()
            return
        if tag in _BREAKS:
            self.flush()
            self.kind = "heading" if tag.startswith("h") and tag[1:].isdigit() else "paragraph"
        elif tag == "br":
            self.text.append(" ")
            self.markup.append("<br>")
        elif tag == "img":
            self.flush()
            url = values.get("data-src") or values.get("data-image") or values.get("src")
            if url:
                self.blocks.append(ImportBlock(type="image", image_url=urljoin(self.base, url),
                                               alt=values.get("alt") or "", href=self.href))
        elif tag == "a":
            self.href = values.get("href") or ""
            self.link_words = []
            self.markup.append(f'<a href="{escape(self.href, quote=True)}">')
        elif tag in _INLINE:
            self.markup.append(f"<{tag}>")

    def handle_endtag(self, tag: str) -> None:
        skipped = any(s for _, s, _ in self.stack)
        if not skipped:
            if tag in _INLINE:
                self.markup.append(f"</{tag}>")
            if tag == "a":
                label = " ".join("".join(self.link_words).split())
                if self.href:
                    self.links.append(ImportLink(text=label, href=self.href))
                self.href = ""
            if tag in _BREAKS:
                self.flush()
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                break

    def handle_data(self, data: str) -> None:
        if any(s for _, s, _ in self.stack):
            return
        self.text.append(data)
        self.markup.append(escape(data))
        if self.href:
            self.link_words.append(data)


def read_fidelity_html(html: str, base: str) -> FidelityHTML:
    reader = FidelityHTML(base)
    reader.feed(html)
    reader.close()
    reader.flush()
    return reader


class NavigationHTML(HTMLParser):
    """Choose one main/header navigation, not footer/content or responsive copies."""
    def __init__(self) -> None:
        super().__init__()
        self.stack: list[tuple[str, bool, bool]] = []
        self.groups: list[list[ImportLink]] = []
        self.active: list[ImportLink] | None = None
        self.href: str | None = None
        self.words: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        hint = " ".join(values.get(k) or "" for k in ("id", "class", "aria-label")).lower()
        footer = tag == "footer" or any(f for _, f, _ in self.stack)
        header = tag == "header" or any(h for _, _, h in self.stack)
        main_hint = any(name in hint for name in ("mainnavigation", "main navigation", "main-nav",
                                                  "header-nav", "topnav", "primary-navigation"))
        if not footer and self.active is None and (main_hint or (tag == "nav" and (header or "primary" in hint))):
            self.active = []
            self.groups.append(self.active)
            tag_key = "navigation:" + tag
        else:
            tag_key = tag
        if tag not in _VOID:
            self.stack.append((tag_key, footer, header))
        if tag == "a" and self.active is not None:
            self.href, self.words = values.get("href"), []

    def handle_data(self, data: str) -> None:
        if self.href is not None:
            self.words.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self.href is not None and self.active is not None:
            label = " ".join("".join(self.words).split())
            if label:
                self.active.append(ImportLink(text=label, href=self.href))
            self.href = None
        for index in range(len(self.stack) - 1, -1, -1):
            key = self.stack[index][0]
            if key in {tag, "navigation:" + tag}:
                if key.startswith("navigation:"):
                    self.active = None
                del self.stack[index:]
                break


def main_navigation(html: str) -> list[ImportLink]:
    reader = NavigationHTML()
    reader.feed(html)
    return next((group for group in reader.groups if group), [])
