"""Source-led Picture First ApplySpec. No starter recipes or provider decisions."""
from __future__ import annotations

from html import escape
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
from app.services.site_import.apply.specs import ApplySpec, MediaSpec, PageSpec
from app.services.site_import.squarespace.fidelity_html import read_fidelity_html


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


def _gallery(page: ImportPage, collection: str, spec: ApplySpec) -> None:
    category = page.path.rstrip("/").rsplit("/", 1)[-1]
    for index, block in enumerate(b for b in page.blocks if b.type == "image"):
        data = block.source_data
        key = f"gallery:{page.path}:{block.source_id or index}"
        description = data.get("body") or data.get("description") or ""
        reader = read_fidelity_html(description, page.source_url)
        words = "\n\n".join(b.text for b in reader.blocks)
        spec.not_moved.extend({"page": page.path, "item": block.source_path or block.source_id or key, **record}
                              for record in reader.omissions)
        materials = data.get("materials") or []
        if isinstance(materials, str):
            materials = [materials]
        spec.media.append(MediaSpec(key=key, image_url=block.image_url or "", media_role="media_image",
                                    title=data.get("title") or block.alt, description=words,
                                    alt_text=block.alt, description_source=description_source(block, page), collection=collection, category=category, sort_order=index,
                                    price=str(data["price"]) if data.get("price") is not None else None,
                                    size=data.get("size"), materials=materials))
        if block.source_path:
            spec.item_destinations[block.source_path] = key


def build_picture_first_spec(plan: ImportPlan, *, contact_email: str | None = None) -> ApplySpec:
    spec = ApplySpec(source_url=plan.source_url, destinations=dict(plan.aliases),
                     source_site_title=plan.site_title, source_site_description=plan.site_description)
    galleries = [p for p in plan.pages if p.kind == "gallery"]
    hub, gallery_order = _hub(plan, galleries)
    collection = hub.path.strip("/") if hub else ""
    gallery_order += [p.path for p in galleries if p.path not in gallery_order]
    # Without a source hub there is no permission to invent a collection page.
    # Standalone galleries retain their address, with their own collection key.
    for page in plan.pages:
        category = page.path.rstrip("/").rsplit("/", 1)[-1]
        spec.destinations[page.path] = f"/{collection}/{category}" if page in galleries and hub else page.path
    navigation = {spec.destinations.get(path, path): (index, link.text)
                  for index, link in reversed(list(enumerate(plan.navigation)))
                  if (path := source_path(link.href, plan.source_url)) is not None}
    site_email = next((email for page in plan.pages for email in page.emails), "")
    for page in plan.pages:
        spec.not_moved.extend(page.not_moved)
        destination = spec.destinations[page.path]
        nav = navigation.get(destination)
        parent = None
        order = nav[0] if nav else None
        template = "content"
        if page.path == "/":
            template = "home"
            photos = []
            for index, block in enumerate(page.blocks):
                if block.type != "image":
                    omit(spec, page, "Home words have no drawable slot", str(index))
                elif len(photos) == 12:
                    omit(spec, page, "more than twelve Home pictures", str(index))
                else:
                    photo: dict[str, Any] = {"photo": image(block, page, spec, home=True)}
                    title = block.source_data.get("title") or block.alt
                    if title:
                        photo["title"] = title
                    photos.append(photo)
                    if block.source_path:
                        spec.destinations[block.source_path] = "/"
            sections = [section("gallery_strip", {"photos": photos}, 0)] if photos else []
            if hub:
                sections.append(section("call_to_action", {"action": link_to(hub.title, hub.path)}, 1))
            content = {"schema": "page.sections.v1", "sections": sections}
        elif page in galleries or page is hub:
            template = "media"
            content = {"page_header": {"heading": page.title,
                       "intro": "".join(f'<p>{b.html or escape(b.text)}</p>' for b in page.blocks if b.type != "image")}}
            if page is hub:
                content = {"page_header": collection_header(page, galleries, spec)}
            if page in galleries:
                _gallery(page, collection or page.path.strip("/"), spec)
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
                                   source_prose=" ".join(b.text for b in page.blocks if b.type != "image"),
                                   picture_count=sum(b.type == "image" for b in page.blocks)))
    return spec
