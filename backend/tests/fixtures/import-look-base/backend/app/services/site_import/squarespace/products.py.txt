"""A Squarespace store page (typeName "products") as an ImportCollection."""
from __future__ import annotations

import re
from typing import Any

from app.schemas.site_import import ImportCollection, ImportProduct
from app.services.site_import.html_blocks import read_blocks

# Store banners such as " - CODE: Covid—19 to apply 30% discount at checkout."
_PROMO = re.compile(r"\s*[-–—]\s*CODE:.*$", re.IGNORECASE)


def clean_collection_title(title: str) -> str:
    return _PROMO.sub("", title).strip() or title.strip()


def read_product(item: dict[str, Any], base_url: str) -> ImportProduct:
    content = item.get("structuredContent") or {}
    variants = content.get("variants") or []
    first = variants[0] if variants else {}
    money = first.get("priceMoney") or {}
    # Sold out only when every variant is: none unlimited, none with stock left.
    sold_out = bool(variants) and not any(
        variant.get("unlimited") or (variant.get("qtyInStock") or 0) > 0 for variant in variants
    )
    images = [image.get("assetUrl") for image in item.get("items") or [] if image.get("assetUrl")]
    if not images and item.get("assetUrl"):
        images = [item["assetUrl"]]
    blocks, _links = read_blocks(item.get("body") or item.get("excerpt") or "")
    path = item.get("fullUrl") or ""
    return ImportProduct(
        source_url=f"{base_url}{path}",
        path=path,
        title=(item.get("title") or "").strip(),
        price=money.get("value"),
        currency=money.get("currency"),
        sold_out=sold_out,
        description="\n\n".join(block.text for block in blocks if block.text),
        image_urls=list(dict.fromkeys(images)),
        sort_order=int(item.get("displayIndex") or 0),
    )


def read_collection(data: dict[str, Any], base_url: str) -> ImportCollection:
    collection = data.get("collection") or {}
    original = (collection.get("title") or "").strip()
    title = clean_collection_title(original)
    path = collection.get("fullUrl") or ""
    return ImportCollection(
        source_url=f"{base_url}{path}",
        path=path.rstrip("/"),
        title=title,
        original_title=original if title != original else None,
        products=[read_product(item, base_url) for item in data.get("items") or []],
    )
