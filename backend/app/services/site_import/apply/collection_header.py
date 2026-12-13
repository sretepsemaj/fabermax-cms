"""Collection words and ordinary links, excluding destinations drawn as covers."""
from __future__ import annotations

import re
from html import unescape
from urllib.parse import urljoin, urlsplit

from app.schemas.site_import import ImportPage
from app.services.site_import.apply.documents import page_documents
from app.services.site_import.apply.specs import ApplySpec
from app.services.site_import.squarespace.fidelity_html import read_fidelity_html


def collection_header(page: ImportPage, galleries: list[ImportPage], spec: ApplySpec) -> dict:
    page_documents(page, spec)
    covers = {urljoin(page.source_url, gallery.path) for gallery in galleries}
    links = []
    for link in page.links:
        absolute = urljoin(page.source_url, link.href)
        if absolute.rstrip("/") in covers or not link.text.strip():
            continue
        # Document destinations are resolved later by the existing rewrite helper.
        href = link.href if link.href.startswith("/") else absolute
        if urlsplit(absolute).scheme in {"http", "https"}:
            links.append({"label": link.text, "href": href})
    words = []
    for block in page.blocks:
        if block.type == "image":
            continue
        html = block.html
        if html:
            html = re.sub(r'<a href="([^"]*)">(.*?)</a>', "", html, flags=re.DOTALL)
            text = " ".join(item.text for item in read_fidelity_html(html, page.source_url).blocks)
        else:
            text = unescape(block.text)
        if text.strip():
            words.append(text)
    return {"heading": page.title, "intro": "\n\n".join(words), **({"links": links} if links else {})}
