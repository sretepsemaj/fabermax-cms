"""Deterministic checks on the rendered local demonstration, not SEO promises."""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from app.cms.demos.roofing import PAGES


class PageFacts(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.title = ""
        self.in_title = False
        self.h1_count = 0
        self.forms = 0
        self.missing_alt = 0
        self.meta: dict[str, str] = {}
        self.canonical = ""
        self.references: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag == "title":
            self.in_title = True
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "form":
            self.forms += 1
        elif tag == "meta":
            self.meta[str(values.get("name") or values.get("property") or "")] = values.get("content") or ""
        if tag == "link" and values.get("rel") == "canonical":
            self.canonical = values.get("href") or ""
        if tag == "img" and not values.get("alt"):
            self.missing_alt += 1
        if tag in {"a", "img", "script", "link"}:
            ref = values.get("src") or values.get("href")
            if ref:
                self.references.append(ref)

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title += data

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False


def review_demo(dist: Path, origin: str) -> dict:
    errors: list[str] = []
    pages = []
    for path, sample in PAGES.items():
        file = dist / path.strip("/") / "index.html"
        if not file.is_file():
            errors.append(f"{path}: missing rendered page")
            continue
        html = file.read_text()
        facts = PageFacts()
        facts.feed(html)
        checks = {
            "title matches reviewed copy": facts.title == sample.seo_title,
            "description matches reviewed copy": facts.meta.get("description") == sample.seo_description,
            "one page heading": facts.h1_count == 1,
            "no live form": facts.forms == 0,
            "image descriptions present": facts.missing_alt == 0,
            "noindex": "noindex" in facts.meta.get("robots", ""),
            "demonstration notice": "Fictional business" in html,
            "canonical": facts.canonical.rstrip("/") == f"{origin}{path}".rstrip("/"),
            "social title": facts.meta.get("og:title") == sample.seo_title,
            "social description": facts.meta.get("og:description") == sample.seo_description,
            "sharing image": facts.meta.get("og:image") == f"{origin}/demo-assets/share.png",
            "no business structured data": "application/ld+json" not in html,
        }
        errors.extend(f"{path}: {name}" for name, passed in checks.items() if not passed)
        for ref in facts.references:
            url = urlsplit(ref)
            if ref.startswith("#"):
                continue
            if url.netloc and url.netloc != urlsplit(origin).netloc:
                errors.append(f"{path}: external reference {ref}")
                continue
            target = (dist / unquote(url.path).lstrip("/")).resolve()
            if not target.is_relative_to(dist.resolve()):
                errors.append(f"{path}: reference escapes demo {ref}")
            elif not target.is_file() and not (target / "index.html").is_file():
                errors.append(f"{path}: broken reference {ref}")
        pages.append({"path": path, "title": facts.title, "description": sample.seo_description, "checks": checks})
    return {"pages": pages, "errors": errors, "passed": not errors}
