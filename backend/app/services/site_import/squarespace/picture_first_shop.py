"""Picture First shop adaptation; the Classic product reader remains authoritative."""
from __future__ import annotations

import re
from urllib.parse import urlsplit

from app.schemas.site_import import ImportBlock
from app.services.site_import.squarespace.products import (
    clean_collection_title,
    read_product,
)


def clean_banner(value: str) -> str:
    """Clean displayed text nodes, never the archived source or surrounding markup."""
    return "".join(clean_collection_title(part)
                   if index % 2 == 0 and re.search(r"[-–—]\s*CODE:", part, re.IGNORECASE) else part
                   for index, part in enumerate(re.split(r"(<[^>]*>)", value)))


def product_blocks(data: dict, base: str) -> list[ImportBlock]:
    blocks = []
    for item in data.get("items") or []:
        product = read_product(item, base)
        photos = item.get("items") or []
        # Missing pictures deliberately reach asset preflight rather than disappearing.
        photo = next((photo for photo in photos if photo.get("assetUrl")), item)
        blocks.append(ImportBlock(
            type="image", image_url=product.image_urls[0] if product.image_urls else "",
            alt=photo.get("altText") or "", source_id=str(item.get("id") or ""),
            source_path=urlsplit(product.path).path,
            source_data={"product": True, "title": clean_banner(product.title),
                         "price": product.price,
                         "body": clean_banner(item.get("body") or item.get("excerpt") or "")},
        ))
    return blocks
