"""Putting a site starter's pages on a site, with sample content in each section.

Each page is made from its recipe: the templates in their looks, filled
with each template's example words and the site's own photos. A page whose
address is taken is left alone, unless `replace` is set, which swaps its
sections for the recipe's (same page template only). New pages start
unpublished. The style guide is set only when the site has none.
"""
from __future__ import annotations

import re
from contextlib import ExitStack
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
from app.services.site_config.commands import ensure_site_config_row
from app.services.site_config.style_guide import get_style_guide, set_style_guide
from app.services.site_starters.cover import starter_cover
from app.services.site_starters.design import plan_design_db, stage_design_db
from app.services.site_starters.picture_first import home_content, story_content
from app.services.site_starters.validate import validate_starter
from app.services.sites.context import existing_site_id


@dataclass
class StarterReport:
    created: list[str] = field(default_factory=list)
    replaced: list[str] = field(default_factory=list)
    kept: list[str] = field(default_factory=list)
    style_guide_set: bool = False
    design_changes: list[str] = field(default_factory=list)

    def lines(self) -> list[str]:
        lines = [f"  created  {path}" for path in self.created]
        lines += [f"  replaced {path}" for path in self.replaced]
        lines += [f"  kept     {path} (already there)" for path in self.kept]
        lines += [f"  design   {path}" for path in self.design_changes]
        if self.style_guide_set:
            lines.append("  style guide set")
        return lines


def _existing_db(db: Session, path: str) -> CmsPage | None:
    return db.execute(
        select(CmsPage).where(CmsPage.site_id == existing_site_id(db), CmsPage.path == path)
    ).scalar_one_or_none()


def _content(recipe: PageRecipe, photos: Any, collection: str) -> dict[str, Any]:
    sections = []
    page_key = re.sub(r"[^a-zA-Z0-9_-]", "_", recipe.path.strip("/") or "home")
    for number, item in enumerate(recipe.sections, start=1):
        layout = BUILTIN_LAYOUTS[item.layout]
        values = sample_values(layout, photos, collection)
        if item.shows == "categories":
            for value in values.values():
                if isinstance(value, dict) and "collection" in value:
                    value["show"] = "categories"
        sections.append({
            "id": f"starter_{page_key}_{number}",
            "type": "slot_section",
            "layout": layout.key,
            "settings": item.settings(),
            "content": {"values": values},
        })
    return story_content(sections)


def plan_starter_db(
    db: Session, starter: SiteStarter, *, replace: bool = False,
    apply_design: bool = False, replace_design: bool = False,
) -> StarterReport:
    """What applying would do, without doing it. Design changes are opt-in."""
    validate_starter(starter)
    report = StarterReport(style_guide_set=not get_style_guide(db).style_guide)
    if apply_design:
        report.design_changes = plan_design_db(db, starter, replace_design=replace_design)
    for recipe in starter.pages:
        page = _existing_db(db, recipe.path)
        if page is None:
            report.created.append(recipe.path)
        elif replace and recipe.sections and page.template == recipe.template:
            report.replaced.append(recipe.path)
        else:
            report.kept.append(recipe.path)
    return report


def apply_starter_db(
    db: Session, starter: SiteStarter, *, replace: bool = False,
    apply_design: bool = False, replace_design: bool = False,
) -> StarterReport:
    report = plan_starter_db(db, starter, replace=replace, apply_design=apply_design, replace_design=replace_design)
    try:
        with ExitStack() as assets:
            config = ensure_site_config_row(db, commit=False)
            config.identity_json = {**config.identity_json, 'page_design': 'picture_first'}
            if report.design_changes:
                stage_design_db(db, starter)
            _stage_pages(db, starter, report, assets)
            if report.style_guide_set:
                set_style_guide(db, starter.style_guide, commit=False)
            db.commit()
    except Exception:
        db.rollback()
        raise
    return report


def _stage_pages(db: Session, starter: SiteStarter, report: StarterReport, assets: ExitStack) -> None:
    photos, collection = site_samples_db(db)
    destination = next(((p.title, p.path) for p in starter.pages if p.path != '/'), ('Home', '/'))

    def content(recipe):
        if recipe.template == 'home':
            return home_content([assets.enter_context(starter_cover(db))], destination)
        return _content(recipe, photos, collection)
    for order, recipe in enumerate(starter.pages, start=1):
        if recipe.path in report.created:
            fields: dict[str, Any] = {
                "title": recipe.title, "path": recipe.path, "template": recipe.template, "published": False,
                "show_in_nav": recipe.in_menu, "nav_order": order * 10,
            }
            # An empty single-level collection without categories cannot draw a gallery.
            if recipe.template == 'media' and not any(p.path.startswith(recipe.path + '/') for p in starter.pages):
                fields['template'] = 'content'
            if recipe.sections or recipe.template == 'home':
                fields['content'] = content(recipe)
            create_admin_page_db(db, CmsPageCreate.model_validate(fields), commit=False)
        elif recipe.path in report.replaced:
            page = _existing_db(db, recipe.path)
            if page is not None:
                update_admin_page_db(db, page, CmsPageUpdate(content=content(recipe)), commit=False)
