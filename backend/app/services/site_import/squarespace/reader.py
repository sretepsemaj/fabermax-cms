"""Reading a whole Squarespace site into an ImportPlan.

Squarespace answers any page address with ?format=json added with the page's
content as structured data: store items with their prices and stock, gallery
images, and the page body. The sitemap says which addresses exist. Only
public pages are read, exactly as a visitor sees them.
"""
from __future__ import annotations

import json
from typing import Any
from urllib.parse import urlsplit

from app.schemas.site_import import ImportCollection, ImportPlan
from app.services.site_import.fetch import Fetcher, ImportFetchError
from app.services.site_import.squarespace.pages import read_page
from app.services.site_import.squarespace.products import read_collection, read_product
from app.services.site_import.squarespace.sitemap import sitemap_paths, split_sections

_PAGE_TYPES = {"page", "gallery"}


def site_base_url(address: str) -> str:
    """https://example.com from example.com, https://www.example.com/about and the like."""
    text = address.strip()
    if "://" not in text:
        text = f"https://{text}"
    parts = urlsplit(text)
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise ValueError(f"Not a website address: {address}")
    return f"{parts.scheme}://{parts.netloc.lower()}"


def read_squarespace_site(address: str, fetcher: Fetcher, *, picture_first: bool = False) -> ImportPlan:
    base = site_base_url(address)
    if picture_first:
        from app.services.site_import.squarespace.picture_first import (
            read_picture_first,
        )

        return read_picture_first(base, fetcher)
    top, children = split_sections(sitemap_paths(fetcher.get_text(f"{base}/sitemap.xml")))
    home_data = _json(fetcher, base, "/")
    website = home_data.get("website") or {}
    plan = ImportPlan(
        source="squarespace",
        source_url=base,
        site_title=(website.get("siteTitle") or "").strip(),
        pages=[read_page(home_data, base, path="/")],
    )
    for path in top:
        if path == "/":
            continue
        try:
            data = _json(fetcher, base, path)
        except (ImportFetchError, ValueError) as exc:
            plan.notes.append(f"Skipped {path}: {exc}")
            continue
        type_name = (data.get("collection") or {}).get("typeName")
        if type_name == "products":
            collection = read_collection(data, base)
            _add_unlisted_products(collection, children.get(path, []), fetcher, base, plan)
            plan.collections.append(collection)
        elif type_name in _PAGE_TYPES:
            page = read_page(data, base, path=path)
            if page.blocks == plan.pages[0].blocks:
                plan.notes.append(f"Skipped {path}: the same content as the home page.")
                continue
            plan.pages.append(page)
            if page.kind == "contact" and not page.emails:
                plan.notes.append(
                    f"{path} shows no email address (a Squarespace form sends to a hidden one): "
                    "set the contact email by hand."
                )
        else:
            plan.notes.append(f"Skipped {path}: a Squarespace {type_name or 'unknown'} page, which the import does not read yet.")
    return plan


def _add_unlisted_products(
    collection: ImportCollection, item_paths: list[str], fetcher: Fetcher, base: str, plan: ImportPlan
) -> None:
    """Products the sitemap lists but the store page left out, read one by one."""
    known = {product.path for product in collection.products}
    for path in item_paths:
        if path in known:
            continue
        try:
            item = _json(fetcher, base, path).get("item")
        except (ImportFetchError, ValueError) as exc:
            plan.notes.append(f"Skipped {path}: {exc}")
            continue
        if not item:
            plan.notes.append(f"Skipped {path}: no product found there.")
            continue
        product = read_product(item, base)
        product.sort_order = len(collection.products)
        collection.products.append(product)
        plan.notes.append(f"Read {path} on its own: the {collection.title} page did not list it.")


def _json(fetcher: Fetcher, base: str, path: str) -> dict[str, Any]:
    text = fetcher.get_text(f"{base}{path}?format=json")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("the page did not answer with Squarespace data; is this a Squarespace site?") from exc
    if isinstance(data, dict):
        return data
    # A ValueError like the one above, so callers note the page and read on.
    raise ValueError("the page did not answer with Squarespace data")
