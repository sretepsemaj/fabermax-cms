from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import SiteConfig
from app.schemas.site_config import SiteConfigPatch, SiteConfigRead, SiteConfigUpdate
from app.services.site_config._defaults import default_site_config
from app.services.site_config._serializers import serialize_site_config


def _merge_patch(current: dict, patch: dict) -> dict:
    next_value = dict(current)
    for key, value in patch.items():
        if (
            isinstance(value, dict)
            and isinstance(next_value.get(key), dict)
        ):
            next_value[key] = _merge_patch(next_value[key], value)
        else:
            next_value[key] = value
    return next_value


def get_site_config_row(db: Session) -> SiteConfig | None:
    return db.get(SiteConfig, 1)


def create_default_site_config_row(db: Session) -> SiteConfig:
    defaults = default_site_config()
    row = SiteConfig(
        id=1,
        identity_json=defaults["identity"],
        brand_json=defaults["brand"],
        theme_json=defaults["theme"],
        seo_defaults_json=defaults["seo_defaults"],
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def ensure_site_config_row(db: Session) -> SiteConfig:
    row = db.get(SiteConfig, 1)
    if row is not None:
        return row

    return create_default_site_config_row(db)


def update_site_config(
    db: Session,
    payload: SiteConfigUpdate,
) -> SiteConfigRead:
    row = ensure_site_config_row(db)

    row.identity_json = payload.identity.model_dump()
    row.brand_json = payload.brand.model_dump()
    row.theme_json = payload.theme.model_dump()
    row.seo_defaults_json = payload.seo_defaults.model_dump()

    db.commit()
    db.refresh(row)

    return serialize_site_config(row)


def patch_site_config(
    db: Session,
    payload: SiteConfigPatch,
) -> SiteConfigRead:
    row = ensure_site_config_row(db)
    updates = payload.model_dump(exclude_unset=True)

    if "identity" in updates and payload.identity is not None:
        row.identity_json = _merge_patch(
            dict(row.identity_json or {}),
            payload.identity.model_dump(exclude_unset=True),
        )
    if "brand" in updates and payload.brand is not None:
        row.brand_json = _merge_patch(
            dict(row.brand_json or {}),
            payload.brand.model_dump(exclude_unset=True),
        )
    if "theme" in updates and payload.theme is not None:
        row.theme_json = _merge_patch(
            dict(row.theme_json or {}),
            payload.theme.model_dump(exclude_unset=True),
        )
    if "seo_defaults" in updates and payload.seo_defaults is not None:
        row.seo_defaults_json = _merge_patch(
            dict(row.seo_defaults_json or {}),
            payload.seo_defaults.model_dump(exclude_unset=True),
        )

    db.commit()
    db.refresh(row)

    return serialize_site_config(row)
