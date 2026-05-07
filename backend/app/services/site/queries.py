from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.site import SiteSettingsRead
from app.services.site._serializers import serialize_site_settings
from app.services.site.commands import get_or_create_site_settings


def read_site_settings(db: Session) -> SiteSettingsRead:
    site_settings = get_or_create_site_settings(db)
    return serialize_site_settings(site_settings)

