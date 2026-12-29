"""Lossless source identities and navigation for the Picture First mapping only."""
from __future__ import annotations

from urllib.parse import urlsplit

from app.schemas.site_import import (
    ImportBlock,
    ImportCollection,
    ImportPage,
    ImportPlan,
)
from app.services.site_import.fetch import Fetcher, ImportFetchError
from app.services.site_import.html_blocks import find_emails, find_phones
from app.services.site_import.seo_words import source_words
from app.services.site_import.squarespace.fidelity_html import (
    main_navigation,
    read_fidelity_html,
)
from app.services.site_import.squarespace.pages import _kind
from app.services.site_import.squarespace.picture_first_shop import (
    clean_banner,
    product_blocks,
)
from app.services.site_import.squarespace.sitemap import sitemap_paths


def fidelity_page(data: dict, base: str, path: str) -> ImportPage:
    collection = data.get("collection") or {}
    type_name = collection.get("typeName")
    clean = clean_banner if type_name == "products" else str
    html = clean(data.get("mainContent") or collection.get("description") or "")
    reader = read_fidelity_html(html, base + path)
    blocks = reader.blocks
    if type_name == "products":
        blocks.extend(product_blocks(data, base))
    if type_name not in {"page", "gallery", "products", None}:
        reader.omissions.append({"reason": f"not moved: Squarespace {type_name}", "part": "collection"})
    if type_name == "gallery":
        for item in data.get("items") or []:
            if not item.get("assetUrl"):
                reader.omissions.append({"reason": "not moved: gallery item without picture", "part": str(item.get("id", ""))})
                continue
            blocks.append(ImportBlock(
                type="image", image_url=item["assetUrl"], alt=item.get("altText") or item.get("title") or "",
                source_path=urlsplit(item.get("fullUrl") or (
                    f'{path.rstrip("/")}/{item["urlId"]}' if item.get("urlId") else "")).path,
                source_id=str(item.get("id") or ""), source_data=item,
            ))
    emails = find_emails(blocks, reader.links)
    phones = find_phones(blocks)
    return ImportPage(source_url=base + path, path=path, title=clean(collection.get("title") or ""),
                      kind="gallery" if type_name == "products" else _kind(path, type_name, html, emails, phones),
                      seo_title=clean(source_words(collection.get("seoTitle"), data.get("seoTitle"))),
                      seo_description=clean(source_words(collection.get("seoDescription"), data.get("seoDescription"))),
                      blocks=blocks, links=reader.links, emails=emails, phones=phones,
                      not_moved=[{"page": path, **record} for record in reader.omissions])


def read_picture_first(base: str, fetcher: Fetcher) -> ImportPlan:
    # Imported lazily to keep the Classic reader independent of this mode.
    from app.services.site_import.squarespace.reader import _json

    paths = sitemap_paths(fetcher.get_text(base + "/sitemap.xml"))
    home = _json(fetcher, base, "/")
    website = home.get("website") or {}
    internal = urlsplit(website.get("internalUrl") or "").netloc.lower()
    plan = ImportPlan(source="squarespace", source_url=base,
                      source_hosts=[internal] if internal.endswith(".squarespace.com") else [],
                      site_title=source_words(website.get("seoTitle"), website.get("siteTitle")),
                      site_description=source_words(website.get("seoDescription"), website.get("siteDescription")),
                      pages=[fidelity_page(home, base, "/")])
    try:
        plan.navigation = main_navigation(fetcher.get_text(base + "/"))
    except ImportFetchError as exc:
        plan.notes.append(f"Main navigation unavailable: {exc}")
    item_paths: set[str] = set()

    def items(data: dict, path: str) -> None:
        collection = data.get("collection") or {}
        if collection.get("typeName") == "products":
            # Even a shop with no products needs an operator-named collection.
            plan.collections.append(ImportCollection(source_url=base + path, path=path,
                                                     title=clean_banner(collection.get("title") or "")))
        for item in data.get("items") or []:
            if item.get("fullUrl"):
                item_paths.add(urlsplit(item["fullUrl"]).path)

    items(home, "/")
    # Collections first so their item addresses are not mistaken for nested pages.
    for path in sorted((p for p in paths if p != "/"), key=lambda p: p.count("/")):
        if path in item_paths:
            continue
        try:
            data = _json(fetcher, base, path)
        except (ImportFetchError, ValueError) as exc:
            plan.notes.append(f"Could not read {path}: {exc}")
            continue
        # Some shops omit a product from the collection JSON but expose it
        # through the sitemap as a standalone item. It is a picture, not an
        # untitled nested CMS page.
        parent_path = path.rsplit('/', 1)[0]
        if data.get('item') and any(shop.path == parent_path for shop in plan.collections):
            gallery = next(page for page in plan.pages if page.path == parent_path)
            gallery.blocks.extend(product_blocks({'items': [data['item']]}, base))
            continue
        items(data, path)
        page = fidelity_page(data, base, path)
        # Only genuine displayed Home copies merge, never arbitrary equal pages.
        if page.blocks and _same_home(page, plan.pages[0]):
            plan.aliases[path] = "/"
            # The alias is not a second page, but its omissions still belong in
            # the report under their original source address.
            plan.pages[0].not_moved.extend(page.not_moved)
            for block in page.blocks:
                if block.source_path:
                    plan.aliases[block.source_path] = "/"
        else:
            plan.pages.append(page)
    return plan


def _same_home(alias: ImportPage, home: ImportPage) -> bool:
    """Compare displayed content, not Squarespace item IDs or duplicated addresses."""
    def content(page: ImportPage) -> list[tuple]:
        return [(block.type, " ".join(block.text.split()), block.image_url, block.alt, block.href,
                 {key: block.source_data.get(key) for key in ("title", "body", "description", "price", "size", "materials")})
                for block in page.blocks]

    def omissions(page: ImportPage) -> list[dict[str, str]]:
        return [{key: value for key, value in record.items() if key not in {"page", "part", "item"}}
                for record in page.not_moved]

    def links(page: ImportPage) -> list[tuple[str, str]]:
        # Formatting is not displayed content, but link destinations still matter.
        return [(" ".join(link.text.split()), link.href) for link in page.links]

    return (content(alias) == content(home) and links(alias) == links(home)
            and omissions(alias) == omissions(home))
