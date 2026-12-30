"""What an import found on another builder's site, before anything is written.

The shapes are the same whichever builder a site comes from: a reader for
Squarespace (and later Wix) fills them in, and the apply step and the preview
only ever see these.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

ImportPageKind = Literal["home", "text", "contact", "gallery"]
ImportBlockType = Literal["heading", "paragraph", "image"]


class ImportBlock(BaseModel):
    """One piece of a page's content, in reading order."""
    type: ImportBlockType
    text: str = ""
    # Images: the full-size address on the old site, and its description.
    image_url: str | None = None
    alt: str = ""
    # Picture First fidelity; Classic extraction remains unchanged.
    html: str = ""
    href: str = ""
    source_path: str = ""
    source_id: str = ""
    source_data: dict = Field(default_factory=dict)


class ImportLink(BaseModel):
    text: str
    href: str


class ImportPage(BaseModel):
    """A page that is not a list of products: home, about, contact, a photo gallery."""
    source_url: str
    path: str
    title: str
    kind: ImportPageKind
    blocks: list[ImportBlock] = Field(default_factory=list)
    links: list[ImportLink] = Field(default_factory=list)
    emails: list[str] = Field(default_factory=list)
    phones: list[str] = Field(default_factory=list)
    not_moved: list[dict[str, str]] = Field(default_factory=list)
    seo_title: str = ""
    seo_description: str = ""


class ImportProduct(BaseModel):
    source_url: str
    path: str
    title: str
    # The amount as the old site shows it, such as "195.00", and its currency.
    price: str | None = None
    currency: str | None = None
    sold_out: bool = False
    description: str = ""
    image_urls: list[str] = Field(default_factory=list)
    sort_order: int = 0


class ImportCollection(BaseModel):
    """A list of products under one address, such as /earrings."""
    source_url: str
    path: str
    title: str
    # The title as the old site had it, when cleaning changed it.
    original_title: str | None = None
    products: list[ImportProduct] = Field(default_factory=list)


class ImportPlan(BaseModel):
    source: Literal["squarespace", "folder", "cms"]
    source_url: str
    site_title: str
    site_description: str = ""
    # Other addresses the old site answered at (Squarespace's own <name>.squarespace.com).
    source_hosts: list[str] = Field(default_factory=list)
    navigation: list[ImportLink] = Field(default_factory=list)
    aliases: dict[str, str] = Field(default_factory=dict)
    pages: list[ImportPage] = Field(default_factory=list)
    collections: list[ImportCollection] = Field(default_factory=list)
    # Things the reader skipped or could not place, for the person reviewing.
    notes: list[str] = Field(default_factory=list)
