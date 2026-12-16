"""Picture First HTML extraction, separate from the Classic plain-text reader."""
from __future__ import annotations

from html import escape
from html.parser import HTMLParser
from urllib.parse import urljoin

from app.schemas.site_import import ImportBlock, ImportLink
from app.services.site_import.squarespace.fidelity_structure import Node, Structure

_BREAKS = {"p", "div", "section", "li", "blockquote", "figure", "h1", "h2", "h3", "h4", "h5", "h6"}
_SKIP = {"script", "style", "template", "noscript", "form", "button", "svg"}
_VOID = {"img", "input", "br", "hr", "meta", "link", "source", "embed"}
_INLINE = {"a", "strong", "em", "b", "i", "u", "sup", "sub"}



class FidelityHTML(HTMLParser):
    def __init__(self, base: str, structure: Structure) -> None:
        super().__init__(convert_charrefs=True)
        self.base = base
        self.nodes = iter(structure.starts)
        self.image_context = _image_context(structure)
        self.blocks: list[ImportBlock] = []
        self.links: list[ImportLink] = []
        self.omissions: list[dict[str, str]] = []
        self.stack: list[tuple[str, bool, str]] = []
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
        node = next(self.nodes)
        reason = node.omission()
        reported = any(r == reason or (r in {"embed", "video", "audio"} and reason in {"iframe", "object", "embed"}) for _, _, r in self.stack)
        if reason and not reported and not skipped:
            self.omissions.append({"reason": f"not moved: {reason}",
                                   "part": values.get("id") or f"{tag}-{len(self.omissions) + 1}"})
        if tag not in _VOID:
            self.stack.append((tag, skipped or tag in _SKIP, reason))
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
                                               alt=values.get("alt") or "", href=self.href,
                                               source_id=self.image_context[id(node)][0],
                                               source_data={"title": values.get("title") or "",
                                                            "nearby_heading": self.image_context[id(node)][1]}))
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


def _image_context(structure: Structure) -> dict[int, tuple[str, str]]:
    positions = {id(node): index for index, node in enumerate(structure.starts)}
    sections: dict[int, int | None] = {}
    parts: dict[int, str] = {}

    def visit(node: Node, section: int | None = None, part: str = "") -> None:
        if node.tag == "section" or "page-section" in node.attrs.get("class", "").split():
            section = id(node)
        part = node.attrs.get("id") or part
        sections[id(node)] = section
        parts[id(node)] = part
        for child in node.nodes():
            visit(child, section, part)

    visit(structure.root)
    headings = [node for node in structure.starts if node.tag in {"h1", "h2", "h3", "h4", "h5", "h6"} and node.words()]
    result = {}
    for node in structure.starts:
        if node.tag != "img":
            continue
        position = positions[id(node)]
        same = [heading for heading in headings if sections[id(node)] is not None and sections[id(heading)] == sections[id(node)]]
        preceding = [heading for heading in headings if positions[id(heading)] < position
                     and sections[id(heading)] is None]
        heading = min(same, key=lambda h: abs(positions[id(h)] - position)) if same else (preceding[-1] if preceding else None)
        result[id(node)] = (parts[id(node)] or f"picture-{position + 1}", heading.words() if heading else "")
    return result


def read_fidelity_html(html: str, base: str) -> FidelityHTML:
    reader = FidelityHTML(base, Structure(html))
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
