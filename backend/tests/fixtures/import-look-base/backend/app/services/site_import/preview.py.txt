"""An import plan as a short report a person can check before anything is written."""
from __future__ import annotations

from app.schemas.site_import import ImportPlan


def preview_lines(plan: ImportPlan) -> list[str]:
    products = [product for collection in plan.collections for product in collection.products]
    images = {url for product in products for url in product.image_urls} | {
        block.image_url for page in plan.pages for block in page.blocks if block.image_url
    }
    counts = f"{len(plan.pages)} pages, {len(plan.collections)} product collections, {len(products)} products, {len(images)} images"
    lines = [
        f"{plan.site_title or plan.source_url} ({plan.source}, {plan.source_url})",
        counts,
        "",
        "Pages:",
    ]
    for page in plan.pages:
        words = sum(len(block.text.split()) for block in page.blocks)
        pictures = sum(1 for block in page.blocks if block.type == "image")
        details = ", ".join(page.emails + page.phones)
        lines.append(f"  {page.path:<28} {page.kind:<8} {page.title!r}: {words} words, {pictures} images"
                     + (f"; {details}" if details else ""))
    lines += ["", "Collections:"]
    for collection in plan.collections:
        sold = sum(1 for product in collection.products if product.sold_out)
        renamed = f" (was {collection.original_title!r})" if collection.original_title else ""
        lines.append(f"  {collection.path:<28} {collection.title!r}{renamed}: "
                     f"{len(collection.products)} products, {sold} sold out")
    if plan.notes:
        lines += ["", "Notes:", *(f"  - {note}" for note in plan.notes)]
    return lines
