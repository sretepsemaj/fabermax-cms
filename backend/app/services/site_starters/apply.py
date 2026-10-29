"""Putting a site starter's pages on a site, with sample content in each section.

Each page is made from its recipe: the templates in their looks, filled
with each template's example words and the site's own photos. A page whose
address is taken is left alone, unless `replace` is set, which swaps its
sections for the recipe's (same page template only). New pages start
unpublished. The style guide is set only when the site has none.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.cms.slot_layouts.samples import sample_values
from app.cms.starters import PageRecipe, SiteStarter
from app.models import CmsPage
from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate
from app.services.cms_pages.commands import create_admin_page_db, update_admin_page_db
from app.services.cms_pages.template_gallery import site_samples_db
from app.services.site_config.style_guide import get_style_guide, set_style_guide
from app.services.sites.context import active_site_id


@dataclass
class StarterReport:
    created: list[str] = field(default_factory=list)
    replaced: list[str] = field(default_factory=list)
    kept: list[str] = field(default_factory=list)
    style_guide_set: bool = False

    def lines(self) -> list[str]:
        lines = [f"  created  {path}" for path in self.created]
        lines += [f"  replaced {path}" for path in self.replaced]
        lines += [f"  kept     {path} (already there)" for path in self.kept]
        if self.style_guide_set:
            lines.append("  style guide set")
        return lines


def _existing_db(db: Session, path: str) -> CmsPage | None:
    return db.execute(
        select(CmsPage).where(CmsPage.site_id == active_site_id(db), CmsPage.path == path)
    ).scalar_one_or_none()


def _content(recipe: PageRecipe, photos: Any, collection: str) -> dict[str, Any]:
    sections = []
    for number, item in enumerate(recipe.sections, start=1):
        layout = BUILTIN_LAYOUTS[item.layout]
        sections.append({
            "id": f"starter_{recipe.path.strip('/') or 'home'}_{number}",
            "type": "slot_section",
            "layout": layout.key,
            "settings": {"variant": item.variant},
            "content": {"values": sample_values(layout, photos, collection)},
        })
    return {"schema": "page.sections.v1", "sections": sections}


def plan_starter_db(db: Session, starter: SiteStarter, *, replace: bool = False) -> StarterReport:
    """What applying would do, without doing it."""
    report = StarterReport(style_guide_set=not get_style_guide(db).style_guide)
    for recipe in starter.pages:
        page = _existing_db(db, recipe.path)
        if page is None:
            report.created.append(recipe.path)
        elif replace and recipe.sections and page.template == recipe.template:
            report.replaced.append(recipe.path)
        else:
            report.kept.append(recipe.path)
    return report


def apply_starter_db(db: Session, starter: SiteStarter, *, replace: bool = False) -> StarterReport:
    report = plan_starter_db(db, starter, replace=replace)
    photos, collection = site_samples_db(db)
    for order, recipe in enumerate(starter.pages, start=1):
        if recipe.path in report.created:
            fields: dict[str, Any] = {
                "title": recipe.title, "path": recipe.path, "template": recipe.template, "published": False,
                "show_in_nav": recipe.in_menu, "nav_order": order * 10,
            }
            if recipe.sections:
                fields["content"] = _content(recipe, photos, collection)
            create_admin_page_db(db, CmsPageCreate.model_validate(fields))
        elif recipe.path in report.replaced:
            page = _existing_db(db, recipe.path)
            if page is not None:
                update_admin_page_db(db, page, CmsPageUpdate(content=_content(recipe, photos, collection)))
    if report.style_guide_set:
        set_style_guide(db, starter.style_guide)
    return report
