"""Turning an import plan into a site built from a starter's templates.

The same plain rules as mapping.py, but every page is made of the
starter's templates (app/cms/starters) and filled with the old site's own
words and photos; nothing is invented, so a starter page with nothing to
fill it (Commissions, for a site that never mentioned commissions) is not
made. Shop collections become categories of one collection named by the
caller, so a piece lives at /<collection>/<category>/<slug>, such as
/jewelry/necklaces/red-tagua, and each category has its gallery page at
/<collection>/<category>, grouped in the menu under /<collection>.

- Home: the starter's home recipe. A hero with the site's name, the home
  page's first words and photo; the collection's pieces; a story from the
  first text page; a card per category with one of its pieces; and an
  invitation to the contact page.
- Text pages: a section per heading and its paragraphs; the page's photos
  go to those sections in order, alternating sides; photos left over make a
  row of photos.
- Contact: the contact and visit template with the email and phone found.
"""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlsplit

from app.cms.starters import SiteStarter
from app.schemas.site_import import (
    ImportBlock,
    ImportCollection,
    ImportPage,
    ImportPlan,
)
from app.services.site_import.apply.mapping import (
    UNTITLED,
    collection_key,
    gallery_content,
    gallery_page,
    image_ref,
    link_to,
    page_path,
    price_text,
)
from app.services.site_import.apply.series import series_category
from app.services.site_import.apply.specs import (
    ApplySpec,
    MediaSpec,
    MenuGroupSpec,
    PageSpec,
)
from app.services.site_import.apply.titles import tidy_title, with_size
from app.utils.slug import slugify

SECTIONS_SCHEMA = "page.sections.v1"
# Lines that were a button or link label on the old page, not words to read.
_LINK_LABEL = re.compile(r"\b(click|tap) here\b|\bread more\b|\blearn more\b", re.IGNORECASE)


def build_starter_spec(
    plan: ImportPlan,
    starter: SiteStarter,
    *,
    site_name: str,
    collection: str,
    collection_label: str,
    contact_email: str | None = None,
    galleries_as_series: bool = False,
) -> ApplySpec:
    spec = ApplySpec(style_guide=starter.style_guide)
    order = iter(range(1, 1000))
    root = f"/{collection}"
    categories = [_category(item, collection, spec, next(order)) for item in plan.collections]
    if galleries_as_series:
        series = (series_category(page, collection, spec, next(order)) for page in plan.pages if page.kind == "gallery")
        categories.extend(item for item in series if item is not None)
    texts = [page for page in plan.pages if page.kind == "text"]
    contact = next((page for page in plan.pages if page.kind == "contact"), None)
    home = next((page for page in plan.pages if page.kind == "home"), None)
    if home is not None:
        spec.pages.append(_home(home, plan, spec, site_name, collection, collection_label, categories, texts, contact))
    if categories:
        spec.pages.append(PageSpec(
            title=collection_label, path=root, template="media", nav_label=collection_label, nav_order=next(order),
            content=gallery_content(collection_label, collection, show_price=bool(plan.collections)),
        ))
        spec.pages.extend(page for page, _ in categories)
        spec.menu_group = MenuGroupSpec(label=collection_label, paths=[page.path for page, _ in categories])
    for page in plan.pages:
        if page.kind == "gallery" and not galleries_as_series:
            spec.pages.append(gallery_page(page, spec, next(order)))
    spec.pages.extend(_text_page(page, spec, next(order)) for page in texts)
    if contact is not None:
        spec.pages.append(_contact(contact, contact_email, spec, next(order)))
    skipped = [page.title for page in starter.pages if page.sections and not _made(page.path, spec)]
    if skipped:
        spec.notes.append(f"Not made, as the old site had nothing for them: {', '.join(skipped)}. Add them when there is something to say.")
    return spec


def _made(path: str, spec: ApplySpec) -> bool:
    return any(page.path == path for page in spec.pages)


def _sections(slug: str, sections: list[tuple[str, str, dict[str, Any]]]) -> dict[str, Any]:
    """Slot sections from (template, look, values)."""
    return {
        "schema": SECTIONS_SCHEMA,
        "sections": [
            {"id": f"imp_{slug}_{index}", "type": "slot_section", "layout": f"slot_section.{template}",
             "settings": {"variant": variant}, "content": {"values": values}}
            for index, (template, variant, values) in enumerate(sections, start=1)
        ],
    }


def _paragraphs(blocks: list[ImportBlock]) -> list[str]:
    """The words to read: paragraphs, without lines that were only a link's label ("PLEASE CLICK HERE")."""
    return [block.text for block in blocks if block.type == "paragraph" and block.text and not _is_label(block.text)]


def _is_label(text: str) -> bool:
    short = len(text) < 60
    return short and (bool(_LINK_LABEL.search(text)) or (text.isupper() and len(text.split()) <= 6))


def _chunks(page: ImportPage) -> list[tuple[str, list[str]]]:
    """The page's text as (heading, paragraphs), in order; text before the first heading has none."""
    chunks: list[tuple[str, list[str]]] = []
    heading, paragraphs = "", []
    for block in page.blocks:
        if block.type == "heading":
            if heading or paragraphs:
                chunks.append((heading, paragraphs))
            heading, paragraphs = block.text, []
        elif block.type == "paragraph" and block.text and not _is_label(block.text):
            paragraphs.append(block.text)
    if heading or paragraphs:
        chunks.append((heading, paragraphs))
    return chunks


def _fit(chunks: list[tuple[str, list[str]]], limit: int = 4800) -> list[tuple[str, list[str]]]:
    """Chunks whose text fits one field: a long one goes on in further chunks without a heading."""
    fitted: list[tuple[str, list[str]]] = []
    for heading, paragraphs in chunks:
        part: list[str] = []
        for paragraph in paragraphs:
            if part and len("\n\n".join([*part, paragraph])) > limit:
                fitted.append((heading, part))
                heading, part = "", []
            part.append(paragraph)
        fitted.append((heading, part))
    return fitted


def _category(item: ImportCollection, collection: str, spec: ApplySpec, order: int) -> tuple[PageSpec, str | None]:
    """A shop collection as a category: its pieces, and its gallery page; with the key of a piece to show for it."""
    category = collection_key(page_path(item.path, item.title))
    first_key: str | None = None
    extra = sized = 0
    for product in item.products:
        if not product.image_urls:
            spec.notes.append(f"{product.title or 'A product'} ({product.path}) has no photo and was left out.")
            continue
        key = f"{category}-{product.sort_order}"
        first_key = first_key or key
        extra += len(product.image_urls) - 1
        tidy = tidy_title(product.title)
        sized += tidy.size is not None
        spec.media.append(MediaSpec(
            key=key, image_url=product.image_urls[0], media_role="media_image",
            title=tidy.title or UNTITLED, description=with_size(product.description, tidy.size),
            alt_text=tidy.title or f"{item.title} piece", price=price_text(product),
            collection=collection, category=category, sort_order=product.sort_order,
        ))
    if extra:
        spec.notes.append(f"{item.title}: {extra} extra product photo(s) were left out; each piece keeps its main photo.")
    if sized:
        spec.notes.append(f"{item.title}: the size moved from {sized} title(s) to the start of the description.")
    page = PageSpec(
        title=item.title, path=f"/{collection}/{category}", template="media", nav_label=item.title,
        nav_order=order, content=gallery_content(item.title, collection, show_price=True),
    )
    return page, first_key


def _home(
    page: ImportPage, plan: ImportPlan, spec: ApplySpec, site_name: str, collection: str, label: str,
    categories: list[tuple[PageSpec, str | None]], texts: list[ImportPage], contact: ImportPage | None,
) -> PageSpec:
    images = [block for block in page.blocks if block.type == "image"]
    words = _paragraphs(page.blocks)
    hero: dict[str, Any] = {"title": site_name or plan.site_title, "intro": _short(words[0], 300, spec, "Home") if words else ""}
    if images:
        hero["photo"] = image_ref(spec, images[0], key="home-1", role="home_image", title=site_name)
    if categories:
        hero["action"] = link_to(f"See the {label.lower()}", f"/{collection}")
    if texts:
        hero["second_action"] = link_to(texts[0].title, page_path(texts[0].path, texts[0].title))
    sections: list[tuple[str, str, dict[str, Any]]] = [("hero", "beside", hero)]
    if categories:
        sections.append(("collection_showcase", "large_first", {
            "title": label, "pieces": {"collection": collection, "category": None, "limit": 7},
            "action": link_to(f"See all {label.lower()}", f"/{collection}"),
        }))
    if texts:
        story = _story(texts[0], spec)
        if story:
            sections.append(("feature_split", "photo_left", story))
    cards = [{"link": link_to(cat_page.title, cat_page.path), **({"photo": {"media": key}} if key else {})}
             for cat_page, key in categories]
    if len(cards) >= 2:
        sections.append(("collections", "cards", {"title": "Collections", "collections": cards}))
    if contact is not None:
        sections.append(("call_to_action", "soft", {
            "title": "Get in touch", "action": link_to(contact.title, page_path(contact.path, contact.title)),
        }))
    outside = [link.href for link in page.links if link.href.startswith("http") and _host(link.href) != _host(plan.source_url)]
    if outside:
        spec.notes.append(f"The old home page linked to {', '.join(outside)}; add {'it' if len(outside) == 1 else 'them'} where {'it belongs' if len(outside) == 1 else 'they belong'}.")
    return PageSpec(title="Home", path="/", template="home", nav_label=None, nav_order=None,
                    show_in_nav=False, content=_sections("home", sections))


def _host(address: str) -> str:
    return (urlsplit(address).hostname or "").removeprefix("www.")


def _short(text: str, limit: int, spec: ApplySpec, where: str) -> str:
    """Text that fits a field: cut at the last sentence (or word) before the limit, and noted for the review."""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    end = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
    short = cut[: end + 1] if end > limit // 2 else cut.rsplit(" ", 1)[0] + "…"
    spec.notes.append(f"{where}: the text was longer than the field holds and was shortened; check it.")
    return short


def _story(page: ImportPage, spec: ApplySpec) -> dict[str, Any] | None:
    """The first heading and its paragraphs of a text page, with its first photo and a link to the page."""
    chunks = _chunks(page)
    if not chunks:
        return None
    heading, paragraphs = chunks[0]
    images = [block for block in page.blocks if block.type == "image"]
    story: dict[str, Any] = {
        "title": _short(heading or page.title, 300, spec, page.title), "story": _short("\n\n".join(paragraphs[:2]), 5000, spec, page.title),
        "action": link_to(page.title, page_path(page.path, page.title)),
    }
    if images:
        slug = slugify(page.title, fallback="page")
        story["photo"] = image_ref(spec, images[0], key=f"home-story-{slug}", role="home_image", title=page.title)
    return story


def _text_page(page: ImportPage, spec: ApplySpec, order: int) -> PageSpec:
    path = page_path(page.path, page.title)
    slug = slugify(page.title, fallback="page").replace("-", "_")
    images = [block for block in page.blocks if block.type == "image"]
    photos = iter(enumerate(images, start=1))
    sections: list[tuple[str, str, dict[str, Any]]] = []
    for index, (heading, paragraphs) in enumerate(_fit(_chunks(page)) or [(page.title, [])]):
        title = _short(heading or (page.title if index == 0 else ""), 300, spec, page.title)
        body = _short("\n\n".join(paragraphs), 5000, spec, page.title)
        photo = next(photos, None)
        if photo is None:
            sections.append(("text", "left", {"title": title, "body": body}))
            continue
        number, block = photo
        sections.append(("feature_split", "photo_left" if len(sections) % 2 == 0 else "photo_right", {
            "title": title, "story": body,
            "photo": image_ref(spec, block, key=f"{slug}-{number}", role="content_image", title=page.title),
        }))
    rest = [{"photo": image_ref(spec, block, key=f"{slug}-{number}", role="content_image", title=page.title)}
            for number, block in photos]
    if rest:
        sections.append(("gallery_strip", "row" if len(rest) > 4 else "grid", {"photos": rest}))
    return PageSpec(title=page.title, path=path, template="content", nav_label=page.title, nav_order=order,
                    content=_sections(slug, sections))


def _contact(page: ImportPage, contact_email: str | None, spec: ApplySpec, order: int) -> PageSpec:
    email = contact_email or (page.emails[0] if page.emails else "")
    if not email:
        spec.notes.append("The contact page has no email address: add one under Pages, Contact.")
    words = _paragraphs(page.blocks)
    images = [block for block in page.blocks if block.type == "image"]
    values: dict[str, Any] = {"title": page.title, "intro": _short(" ".join(words[:2]), 300, spec, page.title)}
    if email:
        values["email"] = link_to(email, f"mailto:{email}")
    if page.phones:
        values["phone"] = link_to(page.phones[0], "tel:" + "".join(c for c in page.phones[0] if c.isdigit() or c == "+"))
    variant = "panel"
    if images:
        values["photo"] = image_ref(spec, images[0], key="contact-1", role="contact_image", title=page.title)
        variant = "beside_photo"
    return PageSpec(title=page.title, path=page_path(page.path, page.title), template="contact",
                    nav_label=page.title, nav_order=order, content=_sections("contact", [("contact_visit", variant, values)]))
