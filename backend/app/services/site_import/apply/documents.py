"""Documents an old page links to, such as press articles in PDF, kept with the new site.

Builders keep a site's files on their own servers: Squarespace's
/s/article.pdf sends a visitor on to static1.squarespace.com, and the file
is gone once the old site closes. So every document a page links to is
downloaded and stored with the site, and the page lists them in a "List of
links" section that opens the stored copies.
"""
from __future__ import annotations

from posixpath import splitext
from typing import Any
from urllib.parse import unquote, urljoin, urlsplit

from app.schemas.site_import import ImportPage
from app.services.media.documents import DOCUMENT_TYPES
from app.services.site_import.apply.specs import ApplySpec, DocumentSpec
from app.utils.slug import slugify


def document_extension(href: str) -> str | None:
    """The extension of a link to a kind of document the site keeps, such as pdf; None for anything else."""
    extension = splitext(unquote(urlsplit(href).path))[1].lower().lstrip(".")
    return extension if extension in DOCUMENT_TYPES else None


def page_documents(page: ImportPage, spec: ApplySpec) -> list[tuple[str, dict[str, Any]]]:
    """Each document the page links to, as (link words, link to fill in), in page order.

    A document linked from two pages is downloaded once.
    """
    found: list[tuple[str, dict[str, Any]]] = []
    for link in page.links:
        extension = document_extension(link.href)
        if extension is None:
            continue
        url = urljoin(page.source_url, link.href)
        document = next((item for item in spec.documents if item.url == url), None)
        if document is None:
            document = DocumentSpec(key=document_key(link.text, spec), url=url, title=link.text, extension=extension)
            spec.documents.append(document)
        if all(placeholder["document"] != document.key for _, placeholder in found):
            found.append((link.text, {"document": document.key, "label": link.text}))
    return found


def document_key(title: str, spec: ApplySpec) -> str:
    """A name for the document, unique in the spec: its file is named after it."""
    base = slugify(title, fallback="document")[:80].strip("-") or "document"
    taken = {document.key for document in spec.documents}
    key, number = base, 2
    while key in taken:
        key, number = f"{base}-{number}", number + 1
    return key
