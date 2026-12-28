from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import SiteConfig
from app.schemas.site_config import SiteConfigRead
from app.services.site_config._defaults import default_site_config
from app.services.site_config._serializers import serialize_site_config
from app.services.site_config.commands import (
    ensure_site_config_row,
    logo_media_resolver,
)
from app.services.sites.context import active_site


def snapshot_config_row(db: Session) -> SiteConfig:
    """Settings for a read-only import rehearsal, even before the first settings save."""
    site = active_site(db)
    row = db.scalar(select(SiteConfig).where(SiteConfig.site_id == site.id))
    if row is not None:
        return row
    defaults = default_site_config()
    return SiteConfig(
        id=1, site_id=site.id, identity_json={**defaults['identity'], 'site_name': site.name},
        theme_json=defaults['theme'], seo_defaults_json=defaults['seo_defaults'], updated_at=site.updated_at,
    )


def get_site_config(db: Session) -> SiteConfigRead:
    row = ensure_site_config_row(db)
    return serialize_site_config(row, logo_media_resolver=logo_media_resolver(db))
