"""Planning and staging a starter's coordinated presentation, never its content.

Staging deliberately does not commit. The starter application owns the
transaction containing the design and the newly created pages.
"""
from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cms.design_families import DESIGN_FAMILIES, DesignFamily
from app.cms.starters import SiteStarter
from app.models import CmsPage, FooterSettings, HeaderNavSettings, SiteConfig
from app.schemas.footer import FooterReplace
from app.schemas.header_nav import HeaderNavReplace
from app.schemas.site_config import (
    SiteConfigUpdate,
    SiteThemeFooterColors,
    SiteThemeScale,
)
from app.services.errors import DomainError
from app.services.footer._serializers import serialize_footer
from app.services.footer.commands import replace_footer
from app.services.header_nav._serializers import serialize_header_nav
from app.services.header_nav.commands import replace_header_nav
from app.services.site_config._defaults import default_site_config
from app.services.site_config.commands import update_site_config
from app.services.sites.context import active_site_id, existing_site_id


def family_for(starter: SiteStarter) -> DesignFamily:
    family = DESIGN_FAMILIES.get(starter.family_key or "")
    if family is None:
        raise DomainError(code="STARTER_DESIGN_MISSING", message="This starter has no registered design family.")
    # Revalidate even code-owned definitions before changing any site data.
    family = DesignFamily.model_validate(family.model_dump(exclude_unset=True))
    # The family (the Skin) shares its look across Styles; the Style decides how pieces
    # sit in their frames, how much it moves and how its pages close (StyleLook).
    scale_choices = {name: value for name, value in (("pictures", starter.pictures), ("motion", starter.pace)) if value is not None}
    if scale_choices:
        scale = (family.theme.scale or SiteThemeScale()).model_copy(update=scale_choices)
        family = family.model_copy(update={"theme": family.theme.model_copy(update={"scale": scale})})
    if starter.footer_tone == "page":
        family = _footer_like_the_page(family)
    return family


def _footer_like_the_page(family: DesignFamily) -> DesignFamily:
    """The footer in the page's colors, set off by a line above it: a calm last scene."""
    colors = family.theme.colors
    page = colors.page if colors else None
    if colors is None or page is None:
        return family
    footer = SiteThemeFooterColors(bg=page.bg, text=page.text, border=page.border)
    theme = family.theme.model_copy(update={"colors": colors.model_copy(update={"footer": footer})})
    design = family.footer.model_copy(update={"show_top_border": True})
    return family.model_copy(update={"theme": theme, "footer": design})


def _changes(before: dict[str, Any], after: dict[str, Any], prefix: str) -> list[str]:
    changes = []
    for key, value in after.items():
        path = f"{prefix}.{key}"
        current = before.get(key)
        if isinstance(value, dict):
            changes.extend(_changes(current if isinstance(current, dict) else {}, value, path))
        elif value != current:
            changes.append(path)
    return changes


def plan_design_db(db: Session, starter: SiteStarter, *, replace_design: bool = False) -> list[str]:
    """Read-only list of presentation fields that would change. No lazy creation."""
    family = family_for(starter)
    site_id = existing_site_id(db)
    header = db.scalar(select(HeaderNavSettings).where(HeaderNavSettings.site_id == site_id))
    footer = db.scalar(select(FooterSettings).where(FooterSettings.site_id == site_id))
    config = db.scalar(select(SiteConfig).where(SiteConfig.site_id == site_id))
    before_header = serialize_header_nav(header).model_dump() if header else HeaderNavReplace().model_dump()
    before_footer = serialize_footer(footer).model_dump() if footer else FooterReplace().model_dump()
    before_theme = dict(config.theme_json or {}) if config else default_site_config()["theme"]
    changes = [
        *_changes(before_header, family.header.model_dump(), "header"),
        *_changes(before_footer, family.footer.model_dump(exclude_unset=True), "footer"),
        *_changes(before_theme, family.theme.model_dump(exclude_unset=True), "theme"),
    ]
    has_pages = db.scalar(select(CmsPage.id).where(CmsPage.site_id == site_id).limit(1)) is not None
    if changes and has_pages and not replace_design:
        raise DomainError(
            code="STARTER_DESIGN_CONFIRM_REQUIRED",
            message="This site already has pages. Review and explicitly allow design replacement; content will be kept.",
            status_code=409,
        )
    return changes


def stage_design_db(db: Session, starter: SiteStarter) -> None:
    family = family_for(starter)
    footer = db.scalar(select(FooterSettings).where(FooterSettings.site_id == active_site_id(db)))
    current = serialize_footer(footer).model_dump(exclude={"id", "updated_at"}) if footer else FooterReplace().model_dump()
    # Unspecified presentation choices (such as existing privacy/social links)
    # are not switched off merely because a family has defaults for them.
    current.update(family.footer.model_dump(exclude_unset=True))
    replace_header_nav(db, family.header, commit=False)
    replace_footer(db, FooterReplace.model_validate(current), commit=False)
    update_site_config(db, SiteConfigUpdate(theme=family.theme), commit=False)
