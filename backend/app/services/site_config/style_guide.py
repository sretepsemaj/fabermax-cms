"""A site's style guide: its look and voice in a few sentences.

Kept apart from the rest of the site settings on purpose: the settings are
public and go into the export, and a full settings save replaces them; the
style guide is a note for the owner and Orion, changed only on its own.
"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import SiteConfig
from app.schemas.site_config import StyleGuideRead
from app.services.site_config.commands import ensure_site_config_row
from app.services.sites.context import existing_site_id


def get_style_guide(db: Session) -> StyleGuideRead:
    row = db.execute(select(SiteConfig).where(SiteConfig.site_id == existing_site_id(db))).scalar_one_or_none()
    return StyleGuideRead(style_guide=(row.style_guide or "") if row else "")


def set_style_guide(db: Session, text: str, *, commit: bool = True) -> StyleGuideRead:
    row = ensure_site_config_row(db, commit=commit)
    row.identity_json = {**row.identity_json, 'page_design': 'picture_first'}
    row.style_guide = text.strip()
    db.commit() if commit else db.flush()
    return StyleGuideRead(style_guide=row.style_guide)
