"""The templates reference page: every built-in template in every look, with sample content.

It is how FaberMax checks a template's design across sites and themes, and
how an operator shows a customer what there is. Sample words come from
each template's examples; photos and collections from the site itself, so
each site's gallery looks like that site. Built by
utils/scripts/template_gallery.py; see orion/workflows/templates-plan.md (T2).
"""
from __future__ import annotations

from itertools import cycle
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cms.picture_first_draws import DRAWS
from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.cms.slot_layouts.samples import sample_values
from app.models import CmsPage
from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate
from app.services.cms_pages.commands import create_admin_page_db, update_admin_page_db
from app.services.media.queries import get_admin_media_labels_db, list_admin_media_db
from app.services.sites.context import active_site_id

GALLERY_PATH = "/templates"


def site_samples_db(db: Session) -> tuple[cycle[dict[str, Any]] | None, str]:
    """The site's first photos, endlessly, and its first collection: what samples are filled from."""
    images = [item for item in list_admin_media_db(db) if item.get("file_path") and item.get("media_type", "image") == "image"]
    photos = cycle([{"source": "path", "path": item["file_path"], "alt": item.get("alt_text") or item.get("title") or "A photo"}
                    for item in images[:12]]) if images else None
    collections = get_admin_media_labels_db(db)["collections"]
    return photos, collections[0]["value"] if collections else ""


def gallery_sections_db(db: Session, *, long_words: bool = False, first_looks: bool = False) -> list[dict[str, Any]]:
    """One section per template and look, in the editor's order; with first_looks, each template's first look only."""
    photos, collection = site_samples_db(db)
    sections = []
    for layout in BUILTIN_LAYOUTS.values():
        # Doorways has a hard Home-only write contract, unlike the older
        # page_kinds recommendations. This reference page is a content page.
        if layout.key == "slot_section.doorways":
            continue
        values = sample_values(layout, photos, collection, long_words=long_words)
        for variant in layout.variants[:1] if first_looks else layout.variants:
            sections.append({
                "id": f"tpl_{layout.key.removeprefix('slot_section.')}_{variant.key}",
                "type": "slot_section",
                "layout": layout.key,
                "settings": {"variant": variant.key},
                "content": {"values": values},
            })
    return sections


def write_template_gallery_db(
    db: Session, *, path: str = GALLERY_PATH, long_words: bool = False, first_looks: bool = False, title: str | None = None,
) -> str:
    """Creates or refreshes the site's templates page, out of the menu; returns its path.

    With long_words, the samples are long (sample_values): the screenshot check's second page.
    With first_looks, each template once, in its first look (the scene catalog).
    """
    # The public page illustrates what the renderer draws, not the editor's
    # full legacy catalog. Variants share one drawing, so show each once.
    sections = []
    for section in gallery_sections_db(db, long_words=long_words, first_looks=True):
        fields = DRAWS['write']['story'].get(section['layout'])
        if not fields:
            continue
        values = section['content']['values']
        section['content']['values'] = {key: values[key] for key in fields if key in values}
        if section['layout'] == 'slot_section.link_list':
            for link in section['content']['values'].get('links', []):
                link.pop('note', None)
        if section['layout'] == 'slot_section.picture_scenes':
            # Leave one of the four story pictures for feature_split.
            section['content']['values']['sections'] = values.get('sections', [])[:3]
        sections.append(section)
    content = {"schema": "page.sections.v1", "sections": sections}
    page = db.execute(
        select(CmsPage).where(CmsPage.site_id == active_site_id(db), CmsPage.path == path)
    ).scalar_one_or_none()
    if page is None:
        create_admin_page_db(db, CmsPageCreate.model_validate({
            "title": title or ("Templates, long words" if long_words else "Templates"), "path": path, "template": "content",
            "published": True, "show_in_nav": False, "content": content,
        }))
    else:
        update_admin_page_db(db, page, CmsPageUpdate(content=content))
    return path
