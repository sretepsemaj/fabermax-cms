"""A photo gallery of the old site as a series of one collection.

For an artist's site, galleries are the work, in series ("Landscapes of New
Mexico", "Desert Greens"). With an import onto a starter and
--galleries-as-series, each gallery becomes a category of the collection,
like a shop collection does: /pastels/landscapes/forest-341, with its gallery
page at /pastels/landscapes, grouped in the menu. The category is the old
address without "-series"; each photo's title on the old site is the
piece's title. A gallery without photos is left out and noted.
"""
from __future__ import annotations

from app.schemas.site_import import ImportPage
from app.services.site_import.apply.mapping import (
    collection_key,
    gallery_content,
    page_path,
)
from app.services.site_import.apply.specs import ApplySpec, MediaSpec, PageSpec


def series_category(page: ImportPage, collection: str, spec: ApplySpec, order: int) -> tuple[PageSpec, str | None] | None:
    """The gallery as a category: its pieces and its page, with the key of its first piece; None when it is empty."""
    images = [block for block in page.blocks if block.type == "image" and block.image_url]
    if not images:
        spec.notes.append(f"{page.title} ({page.path}) has no photos and was left out.")
        return None
    category = collection_key(page_path(page.path, page.title)).removesuffix("-series") or "series"
    keys = []
    for index, block in enumerate(images):
        key = f"{category}-{index}"
        keys.append(key)
        spec.media.append(MediaSpec(
            key=key, image_url=block.image_url or "", media_role="media_image",
            title=block.alt or f"{page.title} {index + 1}", alt_text=block.alt or page.title,
            collection=collection, category=category, sort_order=index,
        ))
    untitled = sum(1 for block in images if not block.alt)
    if untitled:
        spec.notes.append(f"{page.title}: {untitled} photo(s) had no title on the old site and are named by their place in the series.")
    category_page = PageSpec(
        title=page.title, path=f"/{collection}/{category}", template="media", nav_label=page.title,
        nav_order=order, content=gallery_content(page.title, collection, show_price=False),
    )
    return category_page, keys[0]
