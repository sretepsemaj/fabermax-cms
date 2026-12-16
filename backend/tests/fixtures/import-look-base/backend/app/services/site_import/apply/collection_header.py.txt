"""Collection/gallery prose with sentence links and separate acquired documents."""
from __future__ import annotations

from html import escape
from urllib.parse import urljoin

from app.schemas.site_import import ImportPage
from app.services.site_import.apply.documents import page_documents
from app.services.site_import.apply.plain_text import plain_html
from app.services.site_import.apply.specs import ApplySpec


def collection_header(page: ImportPage, galleries: list[ImportPage], spec: ApplySpec) -> dict:
    page_documents(page, spec)
    documents = {document.url for document in spec.documents}
    links = []
    for link in page.links:
        absolute = urljoin(page.source_url, link.href)
        if absolute in documents and link.text.strip():
            links.append({"label": link.text, "href": absolute})
    words = []
    for index, block in enumerate(page.blocks):
        if block.type == "image":
            continue
        def rejected(address: str, part: str = block.source_id or str(index)) -> None:
            spec.not_moved.append({"page": page.path, "part": part,
                                   "reason": f"link not moved: {address}"})
        text = plain_html(block.html or escape(block.text), page.source_url, rejected, documents)
        if text:
            words.append(text)
    return {"heading": page.title, "intro": "\n\n".join(words), **({"links": links} if links else {})}
