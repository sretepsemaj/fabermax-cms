"""The old site's words, photos and documents, each with a short id to refer to it by.

Orion's organizer (services/orion/site_organizer) is shown this catalog and
answers with an outline that names what goes where by id: "t12" for a
paragraph, "i3" for a photo, "d2" for a document. It never copies long text
or addresses, so it cannot change her words or make up a photo, and code
puts the real content in. The ids are given in page order, so the same plan
always gives the same ids, and an outline saved with a plan can be applied
again later.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from urllib.parse import urljoin

from app.schemas.site_import import ImportPage, ImportPlan
from app.services.site_import.apply.documents import document_extension
from app.services.site_import.apply.words import is_label

# The kinds of page the organizer arranges; galleries and shop collections are made by code.
ORGANIZED_KINDS = ("home", "text", "contact")


@dataclass
class SourceText:
    id: str
    page: str
    type: str
    text: str


@dataclass
class SourceImage:
    id: str
    page: str
    url: str
    alt: str
    # Where it sat: the heading it was under and the line just before it, so a photo
    # (of a person, say) stays with its own words even without a description.
    under: str | None = None
    after: str | None = None


@dataclass
class SourceDocument:
    id: str
    page: str
    url: str
    title: str
    extension: str


@dataclass
class SourceCatalog:
    pages: list[ImportPage] = field(default_factory=list)
    texts: dict[str, SourceText] = field(default_factory=dict)
    images: dict[str, SourceImage] = field(default_factory=dict)
    documents: dict[str, SourceDocument] = field(default_factory=dict)


def source_catalog(plan: ImportPlan) -> SourceCatalog:
    """Every home, text and contact page's words, photos and documents, numbered in page order.

    Lines that were only a button's words ("PLEASE CLICK HERE") or a
    document's link are left out, and a photo or document on two pages is
    listed once.
    """
    catalog = SourceCatalog(pages=[page for page in plan.pages if page.kind in ORGANIZED_KINDS])
    seen_images: set[str] = set()
    seen_documents: set[str] = set()
    for page in catalog.pages:
        # A document's name is shown as its link, not as a line of text as well.
        link_words = {link.text for link in page.links if document_extension(link.href)}
        heading: str | None = None
        previous: str | None = None
        for block in page.blocks:
            if block.type == "image" and block.image_url and block.image_url not in seen_images:
                seen_images.add(block.image_url)
                image_id = f"i{len(catalog.images) + 1}"
                catalog.images[image_id] = SourceImage(image_id, page.path, block.image_url, block.alt, heading, previous)
            elif block.type in ("heading", "paragraph") and block.text and not is_label(block.text) and block.text not in link_words:
                text_id = f"t{len(catalog.texts) + 1}"
                catalog.texts[text_id] = SourceText(text_id, page.path, block.type, block.text)
                previous = text_id
                if block.type == "heading":
                    heading = text_id
        for link in page.links:
            extension = document_extension(link.href)
            url = urljoin(page.source_url, link.href)
            if extension is None or url in seen_documents:
                continue
            seen_documents.add(url)
            document_id = f"d{len(catalog.documents) + 1}"
            catalog.documents[document_id] = SourceDocument(document_id, page.path, url, link.text, extension)
    return catalog
