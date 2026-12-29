"""What applying an import will create, decided before anything is written."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.schemas.media_vocabulary import MediaRole


@dataclass
class MediaSpec:
    """One image to download and store, with what the site shows next to it."""
    key: str
    image_url: str
    media_role: MediaRole
    title: str = ""
    description: str = ""
    alt_text: str = ""
    description_source: dict[str, str] = field(default_factory=dict)
    price: str | None = None
    collection: str | None = None
    # With a collection, a category gives the image its own page: /<collection>/<category>/<slug>.
    category: str | None = None
    sort_order: int = 0
    tags: list[str] = field(default_factory=list)
    size: str | None = None
    materials: list[str] = field(default_factory=list)


@dataclass
class DocumentSpec:
    """A file an old page links to, such as a press article in PDF, to download and keep.

    A page links to it as {"document": <key>, "label": <words>}, replaced by
    a link to the stored copy once the documents are in.
    """
    key: str
    url: str
    title: str
    extension: str


@dataclass
class PageSpec:
    """One page, as the admin's create request, with its images still to be filled in.

    A section image is written as {"media": <MediaSpec key>} and replaced by
    the stored image's addresses once the images are in.
    """
    title: str
    path: str
    template: str
    nav_label: str | None
    nav_order: int | None
    content: dict[str, Any]
    # Home stays out of the menu: the site's name and logo already link to it.
    show_in_nav: bool = True
    parent_path: str | None = None
    source_path: str = ""
    source_seo_title: str = ""
    source_seo_description: str = ""
    source_prose: str = ""
    picture_count: int = 0
    # Original collection/gallery URL for replacement of its generated recipe leaves.
    recipe_source_url: str = ""


@dataclass
class MenuGroupSpec:
    """Pages to put under one menu item once they exist, by address."""
    label: str
    paths: list[str]
    # The page that becomes the menu item, when its address is not the label's (/gallery for "Series").
    group_path: str | None = None


@dataclass
class ApplySpec:
    pages: list[PageSpec] = field(default_factory=list)
    # Several collections go under one menu item, named for the review to change.
    menu_group: MenuGroupSpec | None = None
    media: list[MediaSpec] = field(default_factory=list)
    documents: list[DocumentSpec] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    # Set as the site's style guide when it has none (an import onto a starter).
    style_guide: str = ""
    # Exact source identities; item destinations are resolved from uploader results.
    source_url: str = ""
    source_hosts: list[str] = field(default_factory=list)
    destinations: dict[str, str] = field(default_factory=dict)
    item_destinations: dict[str, str] = field(default_factory=dict)
    not_moved: list[dict[str, str]] = field(default_factory=list)
    source_site_title: str = ""
    source_site_description: str = ""
