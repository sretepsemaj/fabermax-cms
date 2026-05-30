from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import SiteSettings
from app.schemas.site import SiteSettingsPatch, SiteSettingsRead, SiteSettingsUpdate
from app.services.site._serializers import serialize_site


def get_site_row(db: Session) -> SiteSettings | None:
    return db.get(SiteSettings, 1)


def create_default_site_row(db: Session) -> SiteSettings:
    site_settings = SiteSettings(id=1, site_name="")
    db.add(site_settings)
    db.commit()
    db.refresh(site_settings)
    return site_settings


def ensure_site_row(db: Session) -> SiteSettings:
    site_settings = db.get(SiteSettings, 1)
    if site_settings is not None:
        return site_settings

    return create_default_site_row(db)


def update_site_settings(
    db: Session,
    payload: SiteSettingsUpdate,
) -> SiteSettingsRead:
    site_settings = ensure_site_row(db)

    site_settings.site_name = payload.site_name
    site_settings.site_name_font = payload.site_name_font
    site_settings.logo_path = payload.logo_path
    site_settings.primary_font = payload.primary_font
    site_settings.theme_json = (
        payload.theme.model_dump(exclude_none=True)
        if payload.theme is not None
        else None
    )
    site_settings.default_seo_title = payload.default_seo_title
    site_settings.default_seo_description = payload.default_seo_description

    db.commit()
    db.refresh(site_settings)

    return serialize_site(site_settings)


def patch_site_settings(
    db: Session,
    payload: SiteSettingsPatch,
) -> SiteSettingsRead:
    site_settings = ensure_site_row(db)
    updates = payload.model_dump(exclude_unset=True)

    if "site_name" in updates:
        site_settings.site_name = payload.site_name or ""
    if "site_name_font" in updates:
        site_settings.site_name_font = payload.site_name_font
    if "logo_path" in updates:
        site_settings.logo_path = payload.logo_path
    if "primary_font" in updates:
        site_settings.primary_font = payload.primary_font
    if "theme" in updates:
        site_settings.theme_json = (
            payload.theme.model_dump(exclude_none=True)
            if payload.theme is not None
            else None
        )
    if "default_seo_title" in updates:
        site_settings.default_seo_title = payload.default_seo_title
    if "default_seo_description" in updates:
        site_settings.default_seo_description = payload.default_seo_description

    db.commit()
    db.refresh(site_settings)

    return serialize_site(site_settings)
