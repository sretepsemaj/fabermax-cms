"""Compare imported values to actual route HTML, not a drawing-field whitelist."""
from __future__ import annotations

import json
import re
from html import unescape
from html.parser import HTMLParser
from typing import Any

from app.services.site_import.apply.plain_text import (
    CANDIDATE,
    TOKEN,
    drawable,
    link_labels,
)


class DrawnContent(HTMLParser):
    def __init__(self, html: str):
        super().__init__(convert_charrefs=True)
        self.words: list[str] = []
        self.alts: list[str] = []
        self.images: set[str] = set()
        self.hidden = 0
        self.adjacent_anchor = False
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag in {"head", "script", "style"}:
            self.hidden += 1
        if self.hidden:
            return
        attributes = dict(attrs)
        # The visitor's slideshow draws later frames from this HTML attribute.
        # Only this rendering payload counts, not arbitrary scripts/metadata.
        if slide_data := attributes.get("data-slides"):
            slides = json.loads(slide_data)
            for slide in slides:
                self.images.add(slide["src"])
                self.alts.append(slide.get("alt", ""))
                self.words.extend([" ", slide.get("title", ""), " ", slide.get("label", ""), " "])
        # Links are separate labels (navigation anchors may have no intervening
        # whitespace in the HTML); do not concatenate their words.
        if tag in {"p", "div", "br", "li", "h1", "h2", "h3", "section"} or (tag == "a" and self.adjacent_anchor):
            self.words.append(" ")
        self.adjacent_anchor = False
        if tag in {"img", "source"}:
            if src := attributes.get("src"):
                self.images.add(src)
            for candidate in (attributes.get("srcset") or "").split(","):
                if candidate.strip():
                    self.images.add(candidate.split()[0])
            self.alts.append(attributes.get("alt") or "")

    def handle_endtag(self, tag):
        if tag in {"head", "script", "style"}:
            self.hidden = max(0, self.hidden - 1)
        if not self.hidden and tag not in {"a", "span", "strong", "em", "b", "i"}:
            self.words.append(" ")
        self.adjacent_anchor = tag == "a"

    def handle_data(self, data):
        if not self.hidden:
            self.words.append(data)
        self.adjacent_anchor = False

    @property
    def text(self):
        return normalize("".join(self.words))


def normalize(value: str) -> str:
    return " ".join(unescape(value).split())


# Structural/transport keys only. Unknown content fields are deliberately inspected.
TRANSPORT = {"id", "type", "layout", "schema", "source", "path", "thumb_path", "shape",
             "href", "target_type", "page_id", "media", "document", "source_url", "source_path"}


def imported_parts(value: Any, part: str = "content"):
    if isinstance(value, dict):
        if value.get("source") == "path" and value.get("path"):
            yield "picture", value["path"], part
        for key, child in value.items():
            if key not in TRANSPORT:
                yield from imported_parts(child, f"{part}.{key}")
    elif isinstance(value, list):
        for i, child in enumerate(value, 1):
            yield from imported_parts(child, f"{part}[{i}]")
    elif isinstance(value, str) and value.strip():
        # Markup isn't prose; anchor URLs/attributes aren't words. Plain email
        # and contact fields still are words, even in an unrecognized value key.
        parsed = DrawnContent(link_labels(value))
        if parsed.text:
            yield "text", parsed.text, part
        for image in sorted(parsed.images):
            yield "picture", image, part


def prose_values(value: Any, part: str = "content"):
    if isinstance(value, dict):
        for key, child in value.items():
            if key not in TRANSPORT:
                yield from prose_values(child, f"{part}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value, 1):
            yield from prose_values(child, f"{part}[{index}]")
    elif isinstance(value, str):
        yield value, part


def code_excerpts(value: str):
    for match in re.finditer(r"<\s*/?\s*[a-z][^>]*(?:>|$)|\bhref\s*=|&lt;", value, re.IGNORECASE):
        yield match[0]
    for match in CANDIDATE.finditer(value):
        token = TOKEN.fullmatch(match[0])
        if token and drawable(token[2]):
            yield match[0]


def missing_parts(path: str, value: Any, html: str, *, details: dict | None = None) -> list[dict]:
    drawn = DrawnContent(html)
    # Parse the real document once. Parsing its visible text as HTML a second
    # time would falsely count escaped tags/attributes as successfully moved words.
    drawn_words = drawn.text
    issues = []
    for raw, part in prose_values(value):
        if part.endswith((".alt", ".alt_text")):
            continue
        excerpts = [excerpt for excerpt in code_excerpts(raw) if normalize(excerpt) in drawn_words]
        if excerpts:
            issues.append({"location": path, "message": f"Code shown as words: {excerpts[0][:120]}",
                           "details": {**(details or {}), "part": part}})
    for kind, wanted, part in imported_parts(value):
        text = normalize(" ".join(drawn.alts)) if part.endswith((".alt", ".alt_text")) else drawn_words
        # Match normalized prose at Unicode word boundaries: "art" must not
        # count as visible merely because the renderer drew "earth" or "arts".
        missing = (wanted not in drawn.images if kind == "picture"
                   else re.search(r"(?<!\w)" + re.escape(wanted) + r"(?!\w)", text) is None)
        if missing:
            message = f'Missing picture: {wanted}.' if kind == "picture" else f'Missing text: {wanted}'
            issues.append({"location": path, "message": message,
                           "details": {**(details or {}), "part": part}})
    return issues


def page_missing_parts(path: str, content: dict, html: str) -> list[dict]:
    issues = missing_parts(path, {k: v for k, v in content.items() if k not in {"sections", "opens_as"}}, html)
    for index, section in enumerate(content.get("sections", []), 1):
        if section.get("type") == "slot_section":
            # The save schema regenerates these layout/compiler fields, not prose.
            # Restrict this exclusion to their exact schema positions: unknown
            # content/values/settings keys (even names such as css) stay inspected.
            section = {**section,
                       "content": {k: v for k, v in section.get("content", {}).items()
                                   if k not in {"source", "css", "scoped_css", "tree", "slots"}},
                       "settings": {k: v for k, v in section.get("settings", {}).items()
                                    if k not in {"variant", "anchor", "transition", "heading_level"}}}
        issues.extend(missing_parts(path, section, html, details={
            "sectionPosition": index, "sectionId": section.get("id", "")}))
    return issues


def picture_route(item: dict) -> str | None:
    if (item.get("media_type") == "image" and item.get("media_role") == "media_image"
            and all(item.get(key) for key in ("collection", "category", "slug"))):
        return f'/{item["collection"]}/{item["category"]}/{item["slug"]}'
    return None


def picture_parts(item: dict) -> dict:
    return {"image": {"source": "path", "path": item["file_path"]},
            **{key: item.get(key) for key in ("title", "alt_text", "description", "price", "materials", "size")}}
