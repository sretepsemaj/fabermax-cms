from __future__ import annotations

from typing import Any

from app.models import SiteConfig
from app.schemas.site_config import (
    SiteBrand,
    SiteConfigRead,
    SiteIdentity,
    SiteSeoDefaults,
    SiteTheme,
)
from app.services.site_config._defaults import default_site_config


def _object(value: Any, fallback: dict[str, Any]) -> dict[str, Any]:
    return value if isinstance(value, dict) else fallback


def serialize_site_config(row: SiteConfig) -> SiteConfigRead:
    defaults = default_site_config()

    return SiteConfigRead(
        id=row.id,
        identity=SiteIdentity.model_validate(
            _object(row.identity_json, defaults["identity"])
        ),
        brand=SiteBrand.model_validate(_object(row.brand_json, defaults["brand"])),
        theme=SiteTheme.model_validate(_object(row.theme_json, defaults["theme"])),
        seo_defaults=SiteSeoDefaults.model_validate(
            _object(row.seo_defaults_json, defaults["seo_defaults"])
        ),
        updated_at=row.updated_at,
    )
