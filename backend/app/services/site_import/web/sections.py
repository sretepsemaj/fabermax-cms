"""Map source blocks to checked FaberMax sections and retain a coverage ledger."""
from __future__ import annotations

from typing import Any
from urllib.parse import urlsplit

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.cms.slot_layouts.html import compile_layout
from app.schemas.page_content.slot_section import SlotSection
from app.services.site_import.web.content import clean_blocks, text_groups
from app.services.site_import.web.proposal import PageEdit


def short(text: str, limit: int = 280) -> str:
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"


def local_link(label: str, path: str) -> dict:
    return {"label": short(label), "target_type": "external_url", "href": path, "page_id": None}


def localize(value: Any, images: dict, paths: set[str]) -> Any:
    if isinstance(value, list):
        return [localize(item, images, paths) for item in value]
    if not isinstance(value, dict):
        return value
    if "source_url" in value:
        media = images.get(value["source_url"], {})
        if media.get("status") != "local":
            raise ValueError(f"An editorial image has not been captured: {value['source_url']}")
        return {"source": "path", "path": media["path"], "alt": value.get("alt") or "Image from the source website"}
    if "href" in value:
        href = value["href"]
        if href not in paths:
            raise ValueError(f"Proposal links must target an imported page, not a live action: {href}")
    return {key: localize(item, images, paths) for key, item in value.items()}


def make_sections(page: dict, edit: PageEdit, images: dict, titles: dict[str, str], number: int) -> tuple[list[dict], dict]:
    original = {b["id"]: b for b in page["blocks"]}
    unknown = (set(edit.corrections) | {ref for ref in edit.evidence if "#" not in ref}) - set(original)
    if unknown:
        raise ValueError(f"Unknown source block references: {sorted(unknown)}")
    corrected = {**page, "blocks": [{**b, "text": edit.corrections.get(b["id"], b["text"])} for b in page["blocks"]]}
    blocks, decisions = clean_blocks(corrected)
    title = edit.title or next((b["text"] for b in blocks if b["type"] == "heading" and b["text"]), page["title"])
    groups = text_groups(blocks, title)
    source_photos = [b for b in blocks if b["type"] == "image"]
    available = [b for b in source_photos if images.get(b["image_url"], {}).get("status") == "local"
                 and "logo" not in (b.get("alt", "") + b["image_url"]).lower()]
    photo_url = edit.hero_image or (available[0]["image_url"] if available else None)
    intro = edit.intro or short(next((g["body"] for g in groups if g["body"]), ""))
    sections, provenance = [], []

    def add(layout: str, variant: str, values: dict, refs: list[str] | None = None, *, opening: bool = False) -> None:
        from app.cms.slot_layouts.values import check_values

        key = f"slot_section.{layout}"
        builtin = BUILTIN_LAYOUTS.get(key)
        if builtin is None or variant not in {v.key for v in builtin.variants}:
            raise ValueError(f"Unknown template/look: {key}/{variant}")
        values = check_values(localize(values, images, set(titles)), compile_layout(builtin.source).slots, builtin.field_label)
        section = SlotSection.model_validate({
            "id": f"migration_{number}_{len(sections) + 1}", "type": "slot_section", "layout": key,
            "settings": {"variant": variant, **({"heading_level": "h1"} if opening else {})},
            "content": {"values": values},
        })
        sections.append(section.model_dump())
        provenance.append({"section_id": section.id, "source_blocks": refs or [], "editorial": not bool(refs)})

    if photo_url and images.get(photo_url, {}).get("status") == "local":
        alt = edit.hero_alt or next((b["alt"] for b in available if b["image_url"] == photo_url), "Image from the source website")
        add("hero", "editorial", {"title": short(title), "eyebrow": "Private redesign study", "intro": intro,
                                  "photo": {"source_url": photo_url, "alt": short(alt) or "Image from the source website"}}, edit.evidence, opening=True)
    else:
        add("text", "article", {"title": short(title), "eyebrow": "Private redesign study", "body": intro}, edit.evidence, opening=True)
    for item in edit.lead_sections:
        # Qualified references can point at other captured source pages; kept
        # for human verification in the review ledger, never fetched here.
        add(item.layout, item.variant, item.values, item.source_refs)
    if page["features"] and edit.render_source_body:
        add("text", "left", {"title": "Preview only — online actions are disabled",
            "body": "The source page contains a form or embedded media. This review does not send enquiries, place calls, load third-party embeds or collect personal information. Those features need separate migration and owner approval."})
    if edit.render_source_body:
        for group in groups:
            if group["body"]:
                add("text", "title_beside", {"title": short(group["title"]), "body": group["body"]}, group["source_blocks"])
            else:
                decisions.extend({"block_id": ref, "reason": "Heading without prose; retained in source review", "original": original[ref]["text"]}
                                 for ref in group["source_blocks"])
    else:
        decisions.extend({"block_id": b["id"], "reason": "Curated proposal replaces this source presentation; original retained in review",
                          "original": b["text"]} for b in blocks if b["type"] != "image")
    # Local photo set: no hotlinks and no invented project names/dates/claims.
    photos = [{"photo": {"source_url": b["image_url"], "alt": short(b["alt"]) or "Source-site photograph; description needs review"}}
              for b in available if b["image_url"] != photo_url]
    if edit.render_source_images:
        for offset in range(0, len(photos), 12):
            add("gallery_strip", "grid", {"title": "Images from the source page", "photos": photos[offset:offset + 12]})
    links = {path: titles[path] for path in edit.index_paths if path in titles}
    if not links and edit.render_source_links:
        for link in page["links"]:
            if urlsplit(link["href"]).netloc != urlsplit(page["source_url"]).netloc:
                continue
            path = urlsplit(link["href"]).path.rstrip("/") or "/"
            if path in titles and path != (urlsplit(page["source_url"]).path.rstrip("/") or "/"):
                links[path] = titles[path]
    items = [{"link": local_link(label, path)} for path, label in links.items()]
    for offset in range(0, len(items), 24):
        add("link_list", "title_beside", {"title": "Explore these pages", "links": items[offset:offset + 24]})
    mapped = {ref for item in provenance for ref in item["source_blocks"]}
    decided = {item["block_id"] for item in decisions}
    return sections, {"sections": provenance, "decisions": decisions,
        "corrections": [{"block_id": key, "before": original[key]["text"], "after": text} for key, text in edit.corrections.items()],
        "unmapped_text_blocks": [b["id"] for b in blocks if b["type"] != "image" and b["id"] not in mapped | decided],
        "source_images": [{"block_id": b["id"], "url": b["image_url"],
            "presentation": "hero" if b["image_url"] == photo_url else "source_gallery" if edit.render_source_images and b in available else "editorial_or_review_only",
            **images.get(b["image_url"], {"status": "not_captured"})} for b in source_photos]}
