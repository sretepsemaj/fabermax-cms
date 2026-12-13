"""Compare imported values to actual route HTML, not a drawing-field whitelist."""
from __future__ import annotations

import json
import re
from html import unescape
from html.parser import HTMLParser
from typing import Any


class DrawnContent(HTMLParser):
    def __init__(self, html: str):
        super().__init__(convert_charrefs=True)
        self.words: list[str] = []
        self.alts: list[str] = []
        self.images: set[str] = set()
        self.hidden = 0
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
        if tag in {"a", "p", "div", "br", "li", "h1", "h2", "h3", "section"}:
            self.words.append(" ")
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
        if not self.hidden and tag not in {"span", "strong", "em", "b", "i"}:
            self.words.append(" ")

    def handle_data(self, data):
        if not self.hidden:
            self.words.append(data)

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
        parsed = DrawnContent(value)
        if parsed.text:
            yield "text", parsed.text, part
        for image in sorted(parsed.images):
            yield "picture", image, part


def missing_parts(path: str, value: Any, html: str, *, details: dict | None = None) -> list[dict]:
    drawn = DrawnContent(html)
    # Rich text may be escaped by the drawing code. Compare its words rather
    # than treating visible markup syntax as part of the imported prose.
    drawn_words = DrawnContent(drawn.text).text
    issues = []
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
    issues = missing_parts(path, {k: v for k, v in content.items() if k != "sections"}, html)
    for index, section in enumerate(content.get("sections", []), 1):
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
