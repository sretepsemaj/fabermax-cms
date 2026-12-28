"""Validate original demo content through normal page contracts, without a DB.

The snapshot is a disposable local rendering input, not a publish/export run
and not a backup of a customer site. No data is fetched from any website.
"""
from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.cms.demos.roofing import PAGES
from app.cms.demos.roofing.common import GUIDE_PATH, SITE_NAME
from app.cms.design_families import DESIGN_FAMILIES
from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.cms.slot_layouts.html import compile_layout
from app.cms.slot_layouts.values import check_values
from app.cms.starters.roofing import ROOFING
from app.schemas.cms_pages import CmsPageCreate
from app.schemas.footer import FooterRead
from app.schemas.header_nav import HeaderNavRead
from app.schemas.site_config import SiteConfigRead
from app.services.cms_pages._templates import prepare_create_fields
from app.services.site_demos.roofing.assets import demo_media
from app.services.site_starters.picture_first import home_content, story_content
from app.services.site_starters.validate import validate_starter

STAMP = datetime(2026, 1, 1, tzinfo=UTC)


def demo_snapshot() -> dict[str, Any]:
    validate_starter(ROOFING)
    if set(PAGES) != {p.path for p in ROOFING.pages}:
        raise ValueError("Every roofing recipe needs its own original demonstration content")
    family = DESIGN_FAMILIES[ROOFING.family_key or ""]
    media = demo_media()
    photos = {m['file_path']: {'source': 'path', 'path': m['file_path'], 'alt': m['alt_text']} for m in media}
    pages = []
    for number, recipe in enumerate(ROOFING.pages, start=1):
        sample = PAGES[recipe.path]
        if len(sample.sections) != len(recipe.sections):
            raise ValueError(f"Sample sections do not match the recipe: {recipe.path}")
        sections = []
        for index, (part, values) in enumerate(zip(recipe.sections, sample.sections, strict=True), start=1):
            layout = BUILTIN_LAYOUTS[part.layout]
            # Unlike a layout swap in the editor, a fixture must not silently lose a misspelled slot.
            checked = check_values(values, compile_layout(layout.source).slots, layout.field_label)
            sections.append({
                "id": f"demo_{number}_{index}", "type": "slot_section", "layout": part.layout,
                "settings": part.settings(),
                "content": {"values": checked},
            })
        fields = prepare_create_fields(CmsPageCreate.model_validate({
            "title": recipe.title, "path": recipe.path, "template": recipe.template,
            # Static renderer flag only. There are no database records or public site.
            "published": True, "show_in_nav": recipe.in_menu or recipe.path == GUIDE_PATH,
            "nav_label": "Field notes" if recipe.path == GUIDE_PATH else None, "nav_order": number * 10,
            "seo_title": sample.seo_title, "seo_description": sample.seo_description,
            "content": home_content(list(photos.values()), ('Read the planning guide', GUIDE_PATH))
            if recipe.template == 'home' else story_content(sections, photos),
        }))
        pages.append({"id": number, **fields, "created_at": STAMP.isoformat(), "updated_at": STAMP.isoformat()})
    footer = FooterRead.model_validate({
        **family.footer.model_dump(), "id": 1, "updated_at": STAMP,
        "show_custom_links": True,
        "content": {
            "tagline": "A fictional roofing studio. Original illustrations. A reusable FaberMax design.",
            "custom_links": [
                {"id": "repair", "label": "Roof repair concept", "href": "/services/roof-repair"},
                {"id": "guide", "label": "Planning guide", "href": GUIDE_PATH},
                {"id": "demo", "label": "About this demonstration", "href": "/contact"},
            ],
            "copyright": {"mode": "custom", "text": "FaberMax design study · Not a real roofing business"},
        },
    })
    site = SiteConfigRead.model_validate({
        "id": 1, "updated_at": STAMP, "identity": {"site_name": SITE_NAME},
        "theme": family.theme.model_dump(), "seo_defaults": {},
    })
    header = HeaderNavRead(id=1, updated_at=STAMP, **family.header.model_dump())
    return {
        "site": {"site_profile": {}, "site_config": site.model_dump(mode="json"),
                 "header_nav": header.model_dump(mode="json"), "footer": footer.model_dump(mode="json")},
        "pages": {"items": pages}, "media": {"items": media},
    }


def write_snapshot(folder: Path) -> None:
    snapshot = demo_snapshot()
    folder.mkdir(parents=True, exist_ok=True)
    for key, value in snapshot.items():
        (folder / f"{key}.json").write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")
