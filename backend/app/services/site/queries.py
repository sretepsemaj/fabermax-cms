from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.site import SiteSettingsRead
from app.services.site._serializers import serialize_site
from app.services.site.commands import ensure_site_row


def get_site_settings(db: Session) -> SiteSettingsRead:
    site_settings = ensure_site_row(db)
    return serialize_site(site_settings)
