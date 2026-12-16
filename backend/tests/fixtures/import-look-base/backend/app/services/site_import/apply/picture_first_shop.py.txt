"""Shop-only price/size rules and gallery title advice, without stock state."""
from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

from app.schemas.site_import import ImportBlock, ImportPage
from app.services.site_import.apply.specs import ApplySpec

_SIZE = re.compile(r"\s*[-–—]\s*(\d+(?:\.\d+)?\s+inch(?:es)?)\s*$", re.IGNORECASE)


class CollectionRequired(ValueError):
    """A shop cannot acquire valid Picture First addresses without a collection."""


def gallery_category(page: ImportPage, *, new_collection: bool = False) -> str:
    slug = page.path.rstrip("/").rsplit("/", 1)[-1]
    return re.sub(r"-\d+$", "", slug) if new_collection else slug


def picture_fields(block: ImportBlock, page: ImportPage, index: int,
                   spec: ApplySpec) -> tuple[str, str | None, str | None]:
    data = block.source_data
    title = data.get("title") or ""
    price = str(data["price"]) if data.get("price") is not None else None
    size = data.get("size")
    if data.get("product"):
        try:
            amount = Decimal(price or "0")
            if not amount.is_finite() or amount <= 0:
                price = None
        except InvalidOperation:
            price = None
        match = _SIZE.search(title)
        if match:
            title, size = title[:match.start()].rstrip(), match[1]
    if not title.strip():
        title = f"{page.title}, picture {index + 1}"
        spec.not_moved.append({"page": page.path, "item": block.source_path,
                               "part": block.source_id or f"picture-{index + 1}",
                               "reason": "title written, please check", "text": title})
    return title, price, size
