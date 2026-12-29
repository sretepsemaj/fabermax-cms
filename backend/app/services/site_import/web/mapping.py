"""Build an isolated preview snapshot and a source-to-proposal audit ledger."""
from __future__ import annotations

import re
from collections import Counter
from datetime import UTC, datetime
from urllib.parse import urlsplit

from app.cms.design_families import DESIGN_FAMILIES
from app.schemas.cms_pages import CmsPageCreate
from app.services.cms_pages._templates import prepare_create_fields
from app.services.site_import.web.proposal import PageEdit, Proposal
from app.services.site_import.web.sections import make_sections, short
from app.services.site_starters.picture_first import home_content, story_content

ARCHIVES = ("/category/", "/tag/", "/author/")
_SAFE_PATH = re.compile(r"/(?:[a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]*")


def page_path(page: dict) -> str:
    path = urlsplit(page["source_url"]).path.rstrip("/") or "/"
    if not _SAFE_PATH.fullmatch(path):
        raise ValueError(f"The captured path needs an explicit URL mapping: {path}")
    return path


def build_snapshot(capture: dict, images: dict, proposal: Proposal) -> tuple[dict, dict]:
    family = DESIGN_FAMILIES.get(proposal.family_key)
    if family is None:
        raise ValueError("Unknown design family")
    source = {page_path(p): p for p in capture["pages"] if p["main_found"] and not urlsplit(p["source_url"]).path.startswith(ARCHIVES)}
    if "/" not in source:
        raise ValueError("A captured homepage is required")
    if set(proposal.pages) - set(source):
        raise ValueError("The proposal edits a page that was not captured")
    evidence = {f"{path}#{b['id']}" for path, page in source.items() for b in page["blocks"]}
    for edit in proposal.pages.values():
        if {ref for ref in edit.evidence if "#" in ref} - evidence:
            raise ValueError("A page edit cites an unknown source block")
        for section in edit.lead_sections:
            if set(section.source_refs) - evidence:
                raise ValueError("An editorial section cites an unknown source block")
        if set(edit.index_paths) - set(source):
            raise ValueError("An editorial index links to an uncaptured page")
    ids = {path: index for index, path in enumerate(source, start=1)}
    menus = {entry.path: entry for entry in proposal.navigation}
    if len(menus) != len(proposal.navigation) or set(menus) - set(ids):
        raise ValueError("Navigation must use distinct captured page paths")
    for entry in menus.values():
        if entry.parent and (entry.parent not in menus or menus[entry.parent].parent or entry.path == entry.parent):
            raise ValueError("Navigation supports one level of valid parent pages")
    titles = {path: proposal.pages.get(path, PageEdit()).title or next(
        (b["text"] for b in page["blocks"] if b["type"] == "heading" and b["text"]), page["title"])
        for path, page in source.items()}
    media = [{"id": i, "media_type": "image", "media_role": "content_image", "file_path": image['path'],
              "width": image['width'], "height": image['height'], "title": proposal.site_name}
             for i, image in enumerate(images.values(), 1) if image.get('status') == 'local']
    photos = {m['file_path']: {'source': 'path', 'path': m['file_path'], 'alt': m['title']} for m in media}
    pages, reviews = [], []
    stamp = datetime.now(UTC).isoformat()
    for path, page in source.items():
        edit = proposal.pages.get(path, PageEdit())
        sections, coverage = make_sections(page, edit, images, titles, ids[path])
        menu = menus.get(path)
        seo_title = edit.seo_title or page["title"] or titles[path]
        seo_description = edit.seo_description if edit.seo_description is not None else (
            page["description"] or f"{titles[path]} — information from {proposal.site_name}."
        )
        content = story_content(sections, photos)
        if path == '/' and photos:
            preferred = sections[0]['content']['values'].get('photo')
            cover = preferred if preferred and preferred.get('path') in photos else next(iter(photos.values()))
            target = next((p for p in titles if p != '/'), '/')
            content = home_content([cover], (titles[target], target))
        fields = prepare_create_fields(CmsPageCreate.model_validate({
            "path": path, "title": short(titles[path]), "template": "home" if path == "/" and photos else "content",
            "published": True, "show_in_nav": menu is not None, "nav_label": menu.label if menu else None,
            "nav_order": list(menus).index(path) * 10 if menu else 1000,
            "nav_parent_id": ids[menu.parent] if menu and menu.parent else None,
            "seo_title": seo_title, "seo_description": seo_description,
            "content": content,
        }))
        pages.append({"id": ids[path], **fields, "created_at": stamp, "updated_at": stamp})
        words = " ".join(b["text"] for b in page["blocks"] if b["type"] == "paragraph")
        issues = []
        if len(words) < 160:
            issues.append("Thin source content: owner input needed; no facts invented to fill it")
        if not page["canonical"]:
            issues.append("Source canonical link missing; preview uses its local URL")
        if not seo_description or len(seo_description) > 170:
            issues.append("Description needs editorial review")
        if len(seo_title) > 75:
            issues.append("Long title: review display, do not blindly truncate")
        if not edit.seo_title or not edit.seo_description:
            issues.append("Metadata retained from source; not yet rewritten")
        if page["features"]:
            issues.append("Forms/embeds disabled and require separate functional migration")
        reviews.append({"path": path, "source_url": page["source_url"], "source_sha256": page["source_sha256"],
                        "before": {"title": page["title"], "description": page["description"], "canonical": page["canonical"],
                                   "h1_count": sum(h["tag"] == "h1" for h in page["headings"])},
                        "proposed": {"title": seo_title, "description": seo_description, "heading": titles[path]},
                        "original_blocks": page["blocks"], "features": page["features"], "issues": issues, **coverage})
    counts = Counter(page["seo_title"] for page in pages)
    for review in reviews:
        if counts[review["proposed"]["title"]] > 1:
            review["issues"].append("Duplicate title retained: compare source articles before merging or rewriting")
    site = {
        "site_profile": {},
        "site_config": {"id": 1, "identity": {"page_design": "picture_first", "site_name": proposal.site_name}, "theme": family.theme.model_dump(), "seo_defaults": {}},
        "header_nav": {"id": 1, **family.header.model_dump()},
        "footer": {"id": 1, **family.footer.model_dump(), "show_custom_links": True, "content": {
            "tagline": "Private migration experiment. Source content and proposed improvements require owner review.",
            "custom_links": [{"id": "review", "label": "Migration review and original metadata", "href": "/_review/", "target": "self"}],
            "copyright": {"mode": "custom", "text": "Private preview · Not a live business website · No enquiries sent"},
        }},
    }
    report = {"source_url": capture["source_url"], "page_count": len(pages), "pages": reviews,
              "inventory": [{**item, "proposal_status": "rendered" if (item.get("path") or urlsplit(item["url"]).path.rstrip("/") or "/") in source
                             else "archive_not_duplicated" if urlsplit(item["url"]).path.startswith(ARCHIVES) else "not_rendered"}
                            for item in capture["inventory"]],
              "image_status": dict(Counter(i["status"] for i in images.values())),
              "notes": [*capture["notes"], "Category/tag/author archives are inventoried, not duplicated into the proposal.",
                        "Source claims, reviews, credentials and technical/legal advice are not independently verified.",
                        "All raw source and original metadata remain in the private capture workspace."]}
    return {"site": site, "pages": {"items": pages}, "media": {"items": media}}, report
