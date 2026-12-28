"""A customer-free proof of the saved family using the real CMS renderer."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw

from app.cms.demos.blueprint import blueprint_values
from app.cms.design_families import DESIGN_FAMILIES
from app.cms.starters import STARTERS
from app.schemas.cms_pages import CmsPageCreate
from app.services.cms_pages._templates import prepare_create_fields
from app.services.export.builder import build_static_astro_export
from app.services.site_demos.roofing.assets import demo_media, write_assets
from app.services.site_starters.catalog import starter_catalog
from app.services.site_starters.picture_first import home_content, story_content


def blueprint_snapshot() -> dict:
    starter = STARTERS["blueprint_one_page"]
    family = DESIGN_FAMILIES[starter.family_key or ""]
    recipe = starter.pages[0]
    sections = [{"id": f"blueprint_{index}", "type": "slot_section", "layout": part.layout, "settings": part.settings(),
                 "content": {"values": values}}
                for index, (part, values) in enumerate(zip(recipe.sections, blueprint_values(version=family.version), strict=True), start=1)]
    media = demo_media()
    photos = {m['file_path']: {'source': 'path', 'path': m['file_path'], 'alt': m['alt_text']} for m in media}
    page = prepare_create_fields(CmsPageCreate.model_validate({
        "title": "Blueprint family example", "path": "/", "template": "home", "published": True, "show_in_nav": False,
        "seo_title": "Blueprint — reusable design family example",
        "seo_description": "A local, neutral example of the saved Blueprint design family, using original demonstration content rather than a customer's identity or assets.",
        "content": home_content(list(photos.values()), ('Our approach', '/approach')),
    }))
    approach = prepare_create_fields(CmsPageCreate(title='Our approach', path='/approach', template='content',
                                                   nav_label='Our approach', seo_title=None, seo_description=None,
                                                   published=True, show_in_nav=True, content=story_content(sections, photos)))
    return {
        "site": {"site_profile": {}, "site_config": {"id": 1, "identity": {"page_design": "picture_first", "site_name": "Example Services", "logo_path": "/demo-assets/logo.png"},
                 "theme": family.theme.model_dump(), "seo_defaults": {}},
                 "header_nav": {"id": 1, **family.header.model_dump()},
                 "footer": {"id": 1, **family.footer.model_dump(), "content": {
                     "tagline": "Blueprint: one saved combination, ready for another business's own content.",
                     "copyright": {"mode": "custom", "text": "Local family example · No real business or enquiries"},
                 }}},
        "pages": {"items": [{"id": 1, **page}, {"id": 2, **approach}]}, "media": {"items": media},
    }


def build_blueprint_preview(workspace: Path, *, base_path: str = "/") -> Path:
    if workspace.exists() and any(workspace.iterdir()):
        raise ValueError("Choose an empty preview directory")
    workspace.mkdir(parents=True, exist_ok=True, mode=0o700)
    snapshot = workspace / "snapshot"
    snapshot.mkdir()
    for key, value in blueprint_snapshot().items():
        (snapshot / f"{key}.json").write_text(json.dumps(value, indent=2))
    (snapshot / 'manifest.json').write_text(json.dumps({'settings': {'base_path': base_path, 'public_site_url': 'http://127.0.0.1:8787'}}))
    public = workspace / "public"
    write_assets(public)
    # An original, simple abstract mark, not a customer's logo.
    logo = Image.new("RGBA", (480, 180))
    draw = ImageDraw.Draw(logo)
    for x, height in ((20, 80), (120, 130), (220, 100), (320, 150)):
        draw.rectangle((x, 170 - height, x + 70, 170), fill="white")
    logo.save(public / "demo-assets/logo.png")
    (public / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    (workspace / "family.json").write_text(json.dumps(next(s for s in starter_catalog() if s["key"] == "blueprint_one_page"), indent=2))
    dist = workspace / "dist"
    build_static_astro_export(snapshot_dir=snapshot, public_dir=public, dist_dir=dist, workspace=workspace,
                             public_site_url="http://127.0.0.1:8787", base_path=base_path, local_demo=True)
    return dist
