"""A site's style guide: its look and voice in a few sentences.

Kept apart from the rest of the site settings on purpose: the settings are
public and go into the export, and a full settings save replaces them; the
style guide is a note for the owner and Orion, changed only on its own.
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.site_config import StyleGuideRead
from app.services.site_config.commands import ensure_site_config_row


def get_style_guide(db: Session) -> StyleGuideRead:
    return StyleGuideRead(style_guide=ensure_site_config_row(db).style_guide or "")


def set_style_guide(db: Session, text: str) -> StyleGuideRead:
    row = ensure_site_config_row(db)
    row.style_guide = text.strip()
    db.commit()
    return StyleGuideRead(style_guide=row.style_guide)
