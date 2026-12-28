"""Turning an import plan into FaberMax pages and images.

Plain rules, no guessing: each kind of page from the old site has one place
in FaberMax, and anything a rule cannot place is left for the review. The
result is an ApplySpec; nothing is downloaded or written here.

- Home: a hero with the site's name, the home page's text and first image,
  a button to the first collection, and a section per link to another site.
  It stays out of the menu, like a Home page made in the admin.
- Text pages: a heading section, then a text section per heading on the page.
- Contact: the intro text and the email and phone found.
- Store collections and photo galleries: a gallery page showing one media
  collection, with prices for products. A sold-out product shows "Sold".
  Every product is filed under the category "pieces", so it opens its own
  page; a finer category, such as its material, is for the review to set.
- Two or more collections go under one menu item, "Collections", whose page
  shows all their pieces. A better name ("Jewelry") is judgment, so the
  review notes ask for one.
"""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlsplit

from app.schemas.media_vocabulary import MediaRole
from app.schemas.site_import import (
    ImportBlock,
    ImportCollection,
    ImportPage,
    ImportPlan,
    ImportProduct,
)
from app.services.site_import.apply.specs import (
    ApplySpec,
    MediaSpec,
    MenuGroupSpec,
    PageSpec,
)
from app.utils.slug import slugify

SECTIONS_SCHEMA = "page.sections.v1"
# Addresses builders make up for untitled pages, such as /new-page-1 or /page-3.
_PLACEHOLDER_PATH = re.compile(r"/(new-page|page)(-\d+)?")
_CURRENCY_SIGNS = {"USD": "$", "CAD": "$", "AUD": "$", "EUR": "€", "GBP": "£"}
PRODUCT_CATEGORY = "pieces"
# What a product without a title is called until someone names it.
UNTITLED = "Untitled"
# The menu item several collections go under, until someone names it.
COLLECTIONS_LABEL = "Collections"


def build_apply_spec(plan: ImportPlan, *, site_name: str, contact_email: str | None = None) -> ApplySpec:
    spec = ApplySpec()
    order = iter(range(1, 1000))
    home = next((page for page in plan.pages if page.kind == "home"), None)
    first_collection = plan.collections[0] if plan.collections else None
    if home is not None:
        spec.pages.append(_home_page(home, plan, site_name, first_collection, spec))
    collection_pages = [_collection_page(collection, spec, next(order)) for collection in plan.collections]
    spec.pages.extend(collection_pages)
    if len(collection_pages) >= 2:
        spec.menu_group = MenuGroupSpec(label=COLLECTIONS_LABEL, paths=[page.path for page in collection_pages])
        titles = ", ".join(page.title for page in collection_pages)
        spec.notes.append(
            f"Name this menu group: '{COLLECTIONS_LABEL}' holds {titles}. Rename it under Pages, Menu."
        )
    for page in plan.pages:
        if page.kind == "gallery":
            spec.pages.append(gallery_page(page, spec, next(order)))
    for page in plan.pages:
        if page.kind == "text":
            spec.pages.append(_text_page(page, spec, next(order)))
    for page in plan.pages:
        if page.kind == "contact":
            spec.pages.append(_contact_page(page, contact_email, spec, next(order)))
    return spec


def price_text(product: ImportProduct) -> str | None:
    """What the gallery shows as the price: "$195", "$19.50", "Sold"."""
    if product.sold_out:
        return "Sold"
    if not product.price or float(product.price) == 0:
        # A $0 price is a placeholder, not a free piece.
        return None
    amount = product.price.removesuffix(".00")
    sign = _CURRENCY_SIGNS.get(product.currency or "")
    return f"{sign}{amount}" if sign else f"{amount} {product.currency or ''}".strip()


def page_path(path: str, title: str) -> str:
    """The old address, unless the builder made it up (/new-page-1) or numbered it (/bracelets-1)."""
    slug = slugify(title, fallback="page")
    # Squarespace numbers a repeated address with a small suffix: /bracelets-1, never /rings-2024.
    if _PLACEHOLDER_PATH.fullmatch(path) or re.fullmatch(rf"/{re.escape(slug)}-\d{{1,2}}", path):
        return f"/{slug}"
    return path or "/"


def _sections(slug: str, sections: list[tuple[str, str, dict[str, Any]]]) -> dict[str, Any]:
    return {
        "schema": SECTIONS_SCHEMA,
        "sections": [
            {"id": f"sec_{slug}_{index}", "type": kind, "layout": layout, "content": content}
            for index, (kind, layout, content) in enumerate(sections, start=1)
        ],
    }


def link_to(label: str, href: str) -> dict[str, Any]:
    return {"label": label, "target_type": "external_url", "page_id": None, "href": href}


def image_ref(spec: ApplySpec, block: ImportBlock, *, key: str, role: MediaRole, title: str) -> dict[str, str]:
    assert block.image_url is not None
    spec.media.append(MediaSpec(key=key, image_url=block.image_url, media_role=role, title=title, alt_text=block.alt or title))
    return {"media": key}


def plain_text(blocks: list[ImportBlock]) -> str:
    return "\n\n".join(block.text for block in blocks if block.type != "image" and block.text)


def _home_page(
    page: ImportPage, plan: ImportPlan, site_name: str, first: ImportCollection | None, spec: ApplySpec
) -> PageSpec:
    images = [block for block in page.blocks if block.type == "image"]
    hero: dict[str, Any] = {"eyebrow": "", "headline": site_name or plan.site_title, "body": plain_text(page.blocks)}
    if images:
        hero["image"] = image_ref(spec, images[0], key="home-1", role="home_image", title=site_name)
    if first is not None:
        hero["primary_action"] = link_to(first.title, page_path(first.path, first.title))
    sections: list[tuple[str, str, dict[str, Any]]] = [("hero", "hero.centered", hero)]
    own_host = urlsplit(plan.source_url).hostname or ""
    outside = [link for link in page.links if (urlsplit(link.href).hostname or own_host).removeprefix("www.") != own_host.removeprefix("www.")]
    for index, link in enumerate(outside, start=2):
        content: dict[str, Any] = {"heading": link.text, "body": "", "action": link_to(link.text, link.href)}
        if index - 1 < len(images):
            content["image"] = image_ref(spec, images[index - 1], key=f"home-{index}", role="home_image", title=link.text)
        sections.append(("image_link_text", "image_link_text.image_right", content))
    return PageSpec(
        title="Home", path="/", template="home", nav_label=None, nav_order=None, show_in_nav=False,
        content=_sections("home", sections),
    )


def _text_page(page: ImportPage, spec: ApplySpec, order: int) -> PageSpec:
    path = page_path(page.path, page.title)
    slug = slugify(page.title, fallback="page").replace("-", "_")
    images = [block for block in page.blocks if block.type == "image"]
    hero: dict[str, Any] = {"eyebrow": "", "headline": page.title, "body": ""}
    if images:
        hero["image"] = image_ref(spec, images[0], key=f"{slug}-1", role="content_image", title=page.title)
    sections: list[tuple[str, str, dict[str, Any]]] = [
        ("content_hero", "content_hero.image_right" if images else "content_hero.centered", hero)
    ]
    heading, paragraphs = "", []
    for block in page.blocks:
        if block.type == "heading":
            if heading or paragraphs:
                sections.append(("rich_text", "rich_text.default", {"heading": heading, "body": "\n\n".join(paragraphs)}))
            heading, paragraphs = block.text, []
        elif block.type == "paragraph":
            paragraphs.append(block.text)
    if heading or paragraphs:
        sections.append(("rich_text", "rich_text.default", {"heading": heading, "body": "\n\n".join(paragraphs)}))
    for index, block in enumerate(images[1:], start=2):
        content = {"heading": "", "body": "", "image": image_ref(spec, block, key=f"{slug}-{index}", role="content_image", title=page.title)}
        sections.append(("image_link_text", "image_link_text.image_left", content))
    return PageSpec(title=page.title, path=path, template="content", nav_label=page.title, nav_order=order, content=_sections(slug, sections))


def _contact_page(page: ImportPage, contact_email: str | None, spec: ApplySpec, order: int) -> PageSpec:
    email = contact_email or (page.emails[0] if page.emails else "")
    if not email:
        spec.notes.append("The contact page has no email address: add one under Pages, Contact.")
    sections: list[tuple[str, str, dict[str, Any]]] = [
        ("contact_intro", "contact_intro.left", {"eyebrow": "", "heading": page.title, "body": plain_text(page.blocks)}),
        ("contact_details", "contact_details.left", {"email": email, "phone": page.phones[0] if page.phones else "", "location": ""}),
    ]
    return PageSpec(
        title=page.title, path=page_path(page.path, page.title), template="contact",
        nav_label=page.title, nav_order=order, content=_sections("contact", sections),
    )


def gallery_content(title: str, collection: str, *, show_price: bool) -> dict[str, Any]:
    return {
        "show_page_header": True,
        "page_header": {"eyebrow": "", "heading": title, "intro": ""},
        "source": {"mode": "filtered", "media_role": "media_image", "collection": collection},
        "display": {
            "layout_variant": "grid", "show_title": True, "show_description": False,
            "show_price": show_price, "show_collection": False, "show_materials": False,
        },
        "links": [],
    }


def collection_key(path: str) -> str:
    """The media collection a gallery page shows: the page's own address picks it."""
    return slugify(path.strip("/"), fallback="gallery")


def _collection_page(collection: ImportCollection, spec: ApplySpec, order: int) -> PageSpec:
    path = page_path(collection.path, collection.title)
    slug = collection_key(path)
    extra = 0
    untitled = []
    for product in collection.products:
        if not product.image_urls:
            spec.notes.append(f"{product.title or 'A product'} ({product.path}) has no photo and was left out.")
            continue
        if not product.title:
            untitled.append(product.path)
        extra += len(product.image_urls) - 1
        spec.media.append(MediaSpec(
            key=f"{slug}-{product.sort_order}",
            image_url=product.image_urls[0],
            media_role="media_image",
            title=product.title or UNTITLED,
            description=product.description,
            alt_text=product.title or f"{collection.title} piece",
            price=price_text(product),
            collection=slug,
            category=PRODUCT_CATEGORY,
            sort_order=product.sort_order,
            tags=["sold"] if product.sold_out else [],
        ))
    if extra:
        spec.notes.append(f"{collection.title}: {extra} extra product photo(s) were left out; each piece keeps its main photo.")
    if untitled:
        spec.notes.append(
            f"{collection.title}: {len(untitled)} product(s) had no title on the old site and are called "
            f"'{UNTITLED}': {', '.join(untitled)}. Name them under Media, or delete them."
        )
    return PageSpec(
        title=collection.title, path=path, template="media", nav_label=collection.title,
        nav_order=order, content=gallery_content(collection.title, slug, show_price=True),
        recipe_source_url=collection.source_url,
    )


def gallery_page(page: ImportPage, spec: ApplySpec, order: int) -> PageSpec:
    path = page_path(page.path, page.title)
    slug = collection_key(path)
    images = [block for block in page.blocks if block.type == "image"]
    for index, block in enumerate(images):
        spec.media.append(MediaSpec(
            key=f"{slug}-{index}", image_url=block.image_url or "", media_role="media_image",
            title=block.alt, alt_text=block.alt or page.title, collection=slug, sort_order=index,
        ))
    return PageSpec(
        title=page.title, path=path, template="media",
        nav_label=page.title, nav_order=order, content=gallery_content(page.title, slug, show_price=False),
        recipe_source_url=page.source_url,
    )
