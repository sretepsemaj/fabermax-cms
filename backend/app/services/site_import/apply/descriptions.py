"""Description drafts are advice, not visible titles or missing-content failures."""
from __future__ import annotations

from app.cms.slot_layouts.values import MAX_TEXT
from app.schemas.site_import import ImportBlock, ImportPage
from app.services.site_import.apply.specs import ApplySpec
from app.services.site_import.seo_words import words


def description_source(block: ImportBlock, page: ImportPage) -> dict[str, str]:
    pictures = [item for item in page.blocks if item.type == "image"]
    number = next(index for index, item in enumerate(pictures, 1) if item is block)
    return {"page": page.path, "part": block.source_id or block.source_path or f"picture-{number}",
            "title": block.source_data.get("title") or "", "page_title": page.title,
            "heading": block.source_data.get("nearby_heading", next((item.text for item in reversed(page.blocks[:page.blocks.index(block)]) if item.type == "heading"), "")),
            "number": str(number), "implicit": "yes" if (block.source_data.get("assetUrl") and
                not str(block.source_data.get("altText") or "").strip() and block.source_data.get("title")) else ""}


def prepare_descriptions(spec: ApplySpec, site_name: str) -> None:
    name = words(site_name) or words(spec.source_site_title)
    for media in spec.media:
        source = media.description_source
        if not source or (media.alt_text.strip() and not source.get("implicit")):
            continue
        description = words(source["title"]) or words(source["heading"]) or f'{words(source["page_title"])}, picture {source["number"]} — {name}'
        kept: list[str] = []
        for word in description.split():
            if len(" ".join([*kept, word])) > MAX_TEXT:
                break
            kept.append(word)
        if not kept:
            raise ValueError(f'{source["page"]}: no whole words fit the picture description')
        media.alt_text = " ".join(kept)
        source["implicit"] = ""
        spec.not_moved.append({"page": source["page"], "part": source["part"],
                               "reason": "description written, please check", "text": media.alt_text})
