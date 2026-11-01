"""Minimal rendered pages for the roofing demo's deterministic review tests."""
from html import escape
from pathlib import Path

from app.cms.demos.roofing import PAGES


def write_demo_review_pages(dist: Path, origin: str = "http://127.0.0.1:8787") -> None:
    for path, sample in PAGES.items():
        file = dist / path.strip("/") / "index.html"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(f'''<!doctype html><html><head>
<title>{escape(sample.seo_title)}</title>
<meta name="description" content="{escape(sample.seo_description, quote=True)}">
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{origin}{path}">
<meta property="og:title" content="{escape(sample.seo_title, quote=True)}">
<meta property="og:description" content="{escape(sample.seo_description, quote=True)}">
<meta property="og:image" content="{origin}/demo-assets/share.png">
</head><body>Fictional business<h1>Example page</h1></body></html>''')
