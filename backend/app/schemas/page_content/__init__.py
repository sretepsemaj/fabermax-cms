"""Pydantic models for page content, the source of truth for each template's JSON.

Sectioned templates (home, contact, content) store `page.sections.v1` with slot
sections only (DES-ONE-5). The media template has its own flat shape.
"""

from app.schemas.page_content._common import PAGE_SECTIONS_SCHEMA
from app.schemas.page_content.contact import ContactPageContent
from app.schemas.page_content.content import ContentPageContent
from app.schemas.page_content.home import HomePageContent
from app.schemas.page_content.media import MediaPageContent, MediaPageRole

__all__ = [
    "PAGE_SECTIONS_SCHEMA",
    "ContactPageContent",
    "ContentPageContent",
    "HomePageContent",
    "MediaPageContent",
    "MediaPageRole",
]
