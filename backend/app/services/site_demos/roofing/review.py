"""Deterministic checks on the rendered local demonstration, not SEO promises."""
from __future__ import annotations

from pathlib import Path
from urllib.parse import unquote, urlsplit

from app.cms.demos.roofing import PAGES
from app.services.site_demos.html_review import PageFacts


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
            "one page heading": facts.h1_count == (0 if path == '/' and 'class="h-page' in html else 1),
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
