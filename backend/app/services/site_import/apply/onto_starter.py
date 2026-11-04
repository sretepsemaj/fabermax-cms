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
  Documents the page links to (press articles in PDF) are kept with the
  site and listed in a list of links; see documents.py.
- Contact: the contact and visit template with the email and phone found.
"""
from __future__ import annotations

from typing import Any
from urllib.parse import urlsplit

from app.cms.starters import SiteStarter
from app.schemas.site_import import (
    ImportCollection,
    ImportPage,
    ImportPlan,
)
from app.services.site_import.apply.documents import as_intro, link_list, page_documents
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
from app.services.site_import.apply.style_pages import with_style_pages
from app.services.site_import.apply.titles import tidy_title, with_size
from app.services.site_import.apply.words import (
    fit_chunks,
    reading_paragraphs,
    shorten,
    text_chunks,
)
from app.utils.slug import slugify

SECTIONS_SCHEMA = "page.sections.v1"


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
    spec, categories = build_collection_spec(
        plan, starter, collection=collection, collection_label=collection_label, galleries_as_series=galleries_as_series,
    )
    order = iter(range(len(spec.pages) + 1, 1000))
    texts = [page for page in plan.pages if page.kind == "text"]
    contact = next((page for page in plan.pages if page.kind == "contact"), None)
    home = next((page for page in plan.pages if page.kind == "home"), None)
    if home is not None and categories and _banner_home(starter):
        spec.pages.insert(0, _banner_home_page(starter, spec, collection, categories, site_name))
    elif home is not None:
        spec.pages.insert(0, _home(home, plan, spec, site_name, collection, collection_label, categories, texts, contact))
    for page in plan.pages:
        if page.kind == "gallery" and not galleries_as_series:
            spec.pages.append(gallery_page(page, spec, next(order)))
    spec.pages.extend(_text_page(page, spec, next(order)) for page in texts)
    if contact is not None:
        spec.pages.append(_contact(contact, contact_email, spec, next(order)))
    dress_galleries(spec, starter)
    with_style_pages(spec, starter, [page.path.rsplit("/", 1)[-1] for page, _ in categories])
    skipped = [page.title for page in starter.pages if page.sections and not _made(page.path, spec)]
    if skipped:
        spec.notes.append(f"Not made, as the old site had nothing for them: {', '.join(skipped)}. Add them when there is something to say.")
    return spec


def build_collection_spec(
    plan: ImportPlan,
    starter: SiteStarter,
    *,
    collection: str,
    collection_label: str,
    galleries_as_series: bool = False,
) -> tuple[ApplySpec, list[tuple[PageSpec, str | None]]]:
    """The collection and its categories: pieces, a gallery page each, grouped in the menu.

    Returns the spec so far and each category's page with the key of a piece to show for it.
    """
    spec = ApplySpec(style_guide=starter.style_guide)
    order = iter(range(1, 1000))
    categories = [_category(item, collection, spec, next(order)) for item in plan.collections]
    if galleries_as_series:
        series = (series_category(page, collection, spec, next(order)) for page in plan.pages if page.kind == "gallery")
        categories.extend(item for item in series if item is not None)
    if categories:
        spec.pages.append(PageSpec(
            title=collection_label, path=f"/{collection}", template="media", nav_label=collection_label,
            nav_order=next(order), content=gallery_content(collection_label, collection, show_price=bool(plan.collections)),
        ))
        spec.pages.extend(page for page, _ in categories)
        spec.menu_group = MenuGroupSpec(
            label=collection_label, paths=[page.path for page, _ in categories], group_path=f"/{collection}",
        )
    return spec, categories


def dress_galleries(spec: ApplySpec, starter: SiteStarter) -> None:
    """Store pages show their pieces the way the starter does (Grid, Drawer or Flow); a Flow
    piece's name comes with its medium (Pastel), and so does an artwork's (pictures whole)."""
    for page in spec.pages:
        display = page.content.get("display") if page.template == "media" else None
        if isinstance(display, dict):
            display["layout_variant"] = starter.gallery_layout
            if starter.gallery_layout == "flow" or (starter.look is not None and starter.look.pictures == "whole"):
                display["show_materials"] = True


def _made(path: str, spec: ApplySpec) -> bool:
    return any(page.path == path for page in spec.pages)


def _sections(slug: str, sections: list[tuple[str, str, dict[str, Any]]], *, h1_at: int | None = None) -> dict[str, Any]:
    """Slot sections from (template, look, values); `h1_at` makes that section's heading the page's h1."""
    return {
        "schema": SECTIONS_SCHEMA,
        "sections": [
            {"id": f"imp_{slug}_{index}", "type": "slot_section", "layout": f"slot_section.{template}",
             "settings": {"variant": variant, **({"heading_level": "h1"} if index == h1_at else {})},
             "content": {"values": values}}
            for index, (template, variant, values) in enumerate(sections, start=1)
        ],
    }


# A home recipe starting with one of these is images only, filled from the collection.
_IMAGE_HOME_FIRSTS = ("slot_section.piece_banner", "slot_section.scroll_collection", "slot_section.home_stage")
# A Style whose home is one screen: nothing of the organized home follows it.
_ONE_SCREEN_HOMES = frozenset({"slot_section.home_stage"})


# Sections of an organized home that an images-only Style's home stands in for.
_STYLE_HOME_REPLACES = frozenset(f"slot_section.{name}" for name in (
    "hero", "collections", "collection_showcase", "piece_banner", "scroll_collection", "moving_gallery",
))


def with_style_home(
    home: PageSpec, starter: SiteStarter, spec: ApplySpec, collection: str,
    categories: list[tuple[PageSpec, str | None]], site_name: str,
) -> PageSpec:
    """An organized home under an images-only Style: the Style's photos first, then the
    organizer's sections that tell or invite (a story, a quote, a call to get in touch).

    The organizer's opening and collection sections are what the Style's photos replace;
    their photos are not imported unless another page uses them. A Style without an
    images-only home, or a store without categories, keeps the organized home.
    """
    if not categories or not _banner_home(starter):
        return home
    style = _banner_home_page(starter, spec, collection, categories, site_name)
    kept = [section for section in home.content["sections"] if section["layout"] not in _STYLE_HOME_REPLACES]
    if any(section["layout"] in _ONE_SCREEN_HOMES for section in style.content["sections"]):
        kept = []
    for section in kept:
        section["settings"].pop("heading_level", None)
    home.content = {**home.content, "sections": [*style.content["sections"], *kept]}
    home.show_in_nav = False
    used = _media_keys([page.content for page in spec.pages if page is not home] + [home.content])
    dropped = [media for media in spec.media if media.media_role == "home_image" and media.key not in used]
    spec.media = [media for media in spec.media if media not in dropped]
    spec.notes.append(f"Home: {starter.label}'s photos open it; the organizer's opening and collection sections were left out"
                      + (f", with {len(dropped)} home photo{'s' if len(dropped) > 1 else ''}." if dropped else "."))
    return home


def _media_keys(value: Any) -> set[str]:
    if isinstance(value, dict):
        keys = {value["media"]} if isinstance(value.get("media"), str) else set()
        return keys.union(*(_media_keys(item) for item in value.values()))
    if isinstance(value, list):
        return set().union(*(_media_keys(item) for item in value))
    return set()


def _banner_home(starter: SiteStarter) -> bool:
    home = next((page for page in starter.pages if page.path == "/"), None)
    return bool(home and home.sections and home.sections[0].layout in _IMAGE_HOME_FIRSTS)


def _banner_home_page(
    starter: SiteStarter, spec: ApplySpec, collection: str, categories: list[tuple[PageSpec, str | None]], site_name: str,
) -> PageSpec:
    """An images-only home: rows of pieces drifting by (Gallery & Jeweler), or pieces
    filling the screen in turn (Gallery flow).

    The first row shows the collection's first pieces, each row after it the
    pieces after those, so no piece shows twice. The site's name is the first
    row's heading: the page's h1 for search engines and screen readers, not
    shown. A recipe that follows its banner with collection tiles gets a photo
    tile per category, showing the category's last piece. A scroll-in collection shows
    the collection's first eight pieces, or one photo per category when its recipe says
    so (with two categories or more), and leads to the whole collection.
    """
    recipe = next(page for page in starter.pages if page.path == "/")
    sections: list[tuple[str, str, dict[str, Any]]] = []
    for index, section in enumerate(recipe.sections):
        if section.layout == "slot_section.piece_banner":
            rows = sum(1 for _, _, values in sections if "pieces" in values)
            pieces: dict[str, Any] = {"collection": collection, "category": None, "limit": 12}
            if rows:
                pieces["offset"] = 12 * rows
            values: dict[str, Any] = {"pieces": pieces}
            if index == 0 and site_name:
                values["title"] = site_name
            sections.append(("piece_banner", section.variant, values))
        elif section.layout == "slot_section.scroll_collection":
            flow: dict[str, Any] = {"collection": collection, "category": None, "limit": 8}
            if section.shows == "categories" and len(categories) >= 2:
                flow["show"] = "categories"
            values = {"pieces": flow}
            if index == 0 and site_name:
                values["title"] = site_name
            if "show" not in flow:
                values["action"] = link_to("See them all", f"/{collection}")
            sections.append(("scroll_collection", section.variant, values))
        elif section.layout == "slot_section.home_stage":
            sections.append(("home_stage", section.variant, _home_stage_values(spec, collection, site_name)))
        elif section.layout == "slot_section.collections":
            cards = []
            for page, first_key in categories:
                category = page.path.rsplit("/", 1)[-1]
                last_key = next((media.key for media in reversed(spec.media) if media.category == category), None) or first_key
                cards.append({"link": link_to(page.title, page.path), **({"photo": {"media": last_key}} if last_key else {})})
            if len(cards) >= 2:
                sections.append(("collections", section.variant, {"title": "Collections", "collections": cards}))
    h1_at = next((index for index, section in enumerate(recipe.sections, start=1) if section.heading_level == "h1"), None)
    return PageSpec(title="Home", path="/", template="home", nav_label=None, nav_order=None, show_in_nav=False,
                    content=_sections("home", sections, h1_at=h1_at if h1_at and h1_at <= len(sections) else None))

def _home_stage_values(spec: ApplySpec, collection: str, site_name: str) -> dict[str, Any]:
    """The one-screen home: the name, the collection's name under it, its first six
    pieces, a link to the work, and the site's own pages along the bottom."""
    store = next((page for page in spec.pages if page.path == f"/{collection}"), None)
    pages = [page for page in spec.pages if page.path != "/" and page.path.count("/") == 1 and page.template != "media"]
    links = [{"link": link_to(store.nav_label or store.title, store.path)}] if store else []
    links += [{"link": link_to(page.nav_label or page.title, page.path)} for page in pages[:3]]
    values: dict[str, Any] = {"pieces": {"collection": collection, "category": None, "limit": 6},
                              "action": link_to("See the work →", f"/{collection}")}
    if site_name:
        values["name"] = site_name
    if store:
        values["tagline"] = store.nav_label or store.title
    if links:
        values["links"] = links
    return values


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
    words = reading_paragraphs(page.blocks)
    hero: dict[str, Any] = {"title": site_name or plan.site_title, "intro": shorten(words[0], 300, spec, "Home") if words else ""}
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


def _story(page: ImportPage, spec: ApplySpec) -> dict[str, Any] | None:
    """The first heading and its paragraphs of a text page, with its first photo and a link to the page."""
    chunks = text_chunks(page)
    if not chunks:
        return None
    heading, paragraphs = chunks[0]
    images = [block for block in page.blocks if block.type == "image"]
    story: dict[str, Any] = {
        "title": shorten(heading or page.title, 300, spec, page.title), "story": shorten("\n\n".join(paragraphs[:2]), 5000, spec, page.title),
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
    documents = page_documents(page, spec)
    chunks = fit_chunks(text_chunks(page, frozenset(text for text, _ in documents)))
    intro = as_intro(chunks) if documents else None
    if documents and (intro is not None or not chunks):
        # A page of documents, perhaps with a line about them: the list is the page.
        sections.append(link_list(shorten(page.title, 300, spec, page.title), intro or "", documents))
        chunks, documents = [], []
    elif not chunks:
        chunks = [(page.title, [])]
    for index, (heading, paragraphs) in enumerate(chunks):
        title = shorten(heading or (page.title if index == 0 else ""), 300, spec, page.title)
        body = shorten("\n\n".join(paragraphs), 5000, spec, page.title)
        photo = next(photos, None)
        if photo is None:
            sections.append(("text", "left", {"title": title, "body": body}))
            continue
        number, block = photo
        sections.append(("feature_split", "photo_left" if len(sections) % 2 == 0 else "photo_right", {
            "title": title, "story": body,
            "photo": image_ref(spec, block, key=f"{slug}-{number}", role="content_image", title=page.title),
        }))
    if documents:
        sections.append(link_list("", "", documents))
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
    words = reading_paragraphs(page.blocks)
    images = [block for block in page.blocks if block.type == "image"]
    values: dict[str, Any] = {"title": page.title, "intro": shorten(" ".join(words[:2]), 300, spec, page.title)}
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
