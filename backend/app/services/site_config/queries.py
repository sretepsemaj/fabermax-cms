from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.site_config import SiteConfigRead
from app.services.site_config._serializers import serialize_site_config
from app.services.site_config.commands import (
    ensure_site_config_row,
    logo_media_resolver,
)


def get_site_config(db: Session) -> SiteConfigRead:
    row = ensure_site_config_row(db)
    return serialize_site_config(row, logo_media_resolver=logo_media_resolver(db))
