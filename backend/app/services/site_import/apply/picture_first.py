"""Source-led Picture First ApplySpec. No starter recipes or provider decisions."""
from __future__ import annotations

from typing import Any
from urllib.parse import urljoin, urlsplit

from app.schemas.site_import import ImportPage, ImportPlan
from app.services.site_import.apply.collection_header import collection_header
from app.services.site_import.apply.descriptions import description_source
from app.services.site_import.apply.mapping import link_to
from app.services.site_import.apply.picture_first_content import (
    image,
    omit,
    section,
    story,
)
from app.services.site_import.apply.picture_first_home import doorways
from app.services.site_import.apply.picture_first_shop import (
    CollectionRequired,
    gallery_category,
    picture_fields,
)
from app.services.site_import.apply.plain_text import plain_html
from app.services.site_import.apply.specs import ApplySpec, MediaSpec, PageSpec
from app.services.site_import.squarespace.fidelity_html import read_fidelity_html
from app.utils.slug import slugify


def source_path(href: str, base: str) -> str | None:
    url = urlsplit(urljoin(base, href))
    if url.netloc.lower().removeprefix("www.") != urlsplit(base).netloc.lower().removeprefix("www."):
        return None
    return url.path.rstrip("/") or "/"


def _hub(plan: ImportPlan, galleries: list[ImportPage]) -> tuple[ImportPage | None, list[str]]:
    paths = {p.path for p in galleries}
    candidates = []
    for page in plan.pages:
        if page.kind != "text":
            continue
        linked = list(dict.fromkeys(path for block in page.blocks if block.type == "image" and block.href
                                    if (path := source_path(block.href, plan.source_url)) in paths))
        if linked:
            candidates.append((page, linked))
    return max(candidates, key=lambda candidate: len(candidate[1])) if candidates else (None, [])


def _gallery(page: ImportPage, collection: str, spec: ApplySpec, *, new_collection: bool = False) -> None:
    category = gallery_category(page, new_collection=new_collection)
    for index, block in enumerate(b for b in page.blocks if b.type == "image"):
        data = block.source_data
        key = f"gallery:{page.path}:{block.source_id or index}"
        description = data.get("body") or data.get("description") or ""
        reader = read_fidelity_html(description, page.source_url)
        words = "\n\n".join(b.text for b in reader.blocks)
        spec.not_moved.extend({"page": page.path, "item": block.source_path or block.source_id or key, **record}
                              for record in reader.omissions)
        if data.get("product"):
            words = plain_html(description, page.source_url,
                               lambda address, part=block.source_id: omit(spec, page, f"link not moved: {address}", part))
        title, price, size = picture_fields(block, page, index, spec)
        materials = data.get("materials") or []
        if isinstance(materials, str):
            materials = [materials]
        spec.media.append(MediaSpec(key=key, image_url=block.image_url or "", media_role="media_image",
                                    title=title, description=words,
                                    alt_text=block.alt, description_source=description_source(block, page), collection=collection, category=category, sort_order=index,
                                    price=price, size=size, materials=materials))
        if block.source_path:
            spec.item_destinations[block.source_path] = key


def build_picture_first_spec(plan: ImportPlan, *, contact_email: str | None = None,
                             collection: str | None = None) -> ApplySpec:
    spec = ApplySpec(source_url=plan.source_url, source_hosts=list(plan.source_hosts), destinations=dict(plan.aliases),
                     source_site_title=plan.site_title, source_site_description=plan.site_description)
    galleries = [p for p in plan.pages if p.kind == "gallery"]
    hub, gallery_order = _hub(plan, galleries)
    new_collection = hub is None and bool(collection)
    if plan.collections and hub is None and not collection:
        raise CollectionRequired("Picture First shops need a collection. Add --collection <name> before importing.")
    pages = list(plan.pages)
    if new_collection:
        collection = slugify(collection or "", fallback="collection")
        path = "/" + collection
        if any(page.path == path for page in pages):
            raise CollectionRequired(f"Collection address {path} is already a source page; choose another --collection.")
        hub = ImportPage(source_url=plan.source_url + path, path=path,
                         title=collection.replace("-", " ").capitalize(), kind="text")
        pages.append(hub)
    collection = hub.path.strip("/") if hub else ""
    gallery_order += [p.path for p in galleries if p.path not in gallery_order]
    # Without a hub or explicit collection, ordinary standalone galleries stay put.
    for page in pages:
        category = gallery_category(page, new_collection=new_collection)
        spec.destinations[page.path] = f"/{collection}/{category}" if page in galleries and hub else page.path
    navigation = {spec.destinations.get(path, path): (index, link.text)
                  for index, link in reversed(list(enumerate(plan.navigation)))
                  if (path := source_path(link.href, plan.source_url)) is not None}
    if new_collection and hub:
        old_places = [navigation[spec.destinations[p.path]][0] for p in galleries
                      if spec.destinations[p.path] in navigation]
        navigation[hub.path] = (min(old_places) if old_places else len(plan.navigation), hub.title)
    joined = {page.path for page in galleries} if plan.collections and hub else set()
    site_email = next((email for page in plan.pages for email in page.emails), "")
    for page in pages:
        spec.not_moved.extend(page.not_moved)
        destination = spec.destinations[page.path]
        # A source link or alias to Home is deliberately not imported as a menu entry.
        nav = None if destination == "/" else navigation.get(destination)
        parent = None
        order = nav[0] if nav else None
        template = "content"
        content: dict[str, Any]
        source_prose = " ".join(b.text for b in page.blocks if b.type != "image")
        if page.path == "/":
            template = "home"
            doors = doorways(page, spec, joined, hub.path if hub else "", hub.title if hub else "")
            photos = []
            for index, block in enumerate(page.blocks if doors is None else []):
                if block.type != "image":
                    omit(spec, page, "Home words have no drawable slot", str(index))
                elif len(photos) == 12:
                    omit(spec, page, "more than twelve Home pictures", str(index))
                else:
                    photo: dict[str, Any] = {"photo": image(block, page, spec, home=True)}
                    title = block.source_data.get("title") or block.alt
                    if title:
                        photo["title"] = plain_html(title, page.source_url, lambda address, page=page, index=index: omit(spec, page, f"link not moved: {address}", str(index)))
                    photos.append(photo)
                    if block.source_path:
                        spec.destinations[block.source_path] = "/"
            sections = [section("gallery_strip", {"photos": photos}, 0)] if photos else []
            if doors is not None:
                sections = doors
                # Omitted captions/instructions are advice, not newly generated Home SEO.
                source_prose = " ".join(door["title"] for slot in doors for door in slot["content"]["values"]["doors"])
            elif hub:
                sections.append(section("call_to_action", {"action": link_to(
                    f"See the {hub.title.lower()}" if new_collection else hub.title, hub.path)}, 1))
            content = {"schema": "page.sections.v1", "sections": sections}
        elif page in galleries or page is hub:
            template = "media"
            content = {"page_header": collection_header(page, galleries, spec)}
            if page in galleries:
                if page.path in joined or any(shop.path == page.path for shop in plan.collections):
                    content["opens_as"] = "grid"
                _gallery(page, collection or page.path.strip("/"), spec, new_collection=new_collection)
                if hub:
                    parent = hub.path
                    order = gallery_order.index(page.path)
                    if nav is not None:
                        spec.not_moved.append({"page": page.path, "part": "main navigation menu place",
                                               "reason": "menu place not moved: this gallery was in the old menu; "
                                               f"it is listed under {hub.title}"})
        else:
            template = "contact" if page.kind == "contact" else "content"
            content = story(page, spec, contact_email or (page.emails[0] if page.emails else site_email))
        spec.pages.append(PageSpec(title=page.title, path=destination, template=template, nav_label=nav[1] if nav else None,
                                   nav_order=order, show_in_nav=nav is not None, parent_path=parent,
                                   source_path=page.path, content=content,
                                   source_seo_title=page.seo_title, source_seo_description=page.seo_description,
                                   source_prose=source_prose,
                                   picture_count=sum(b.type == "image" for b in page.blocks)))
    return spec
