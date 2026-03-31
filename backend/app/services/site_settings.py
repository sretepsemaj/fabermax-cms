from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import SiteSettings
from app.schemas.site_settings import SiteSettingsRead, SiteSettingsUpdate


def _serialize_site_settings(site_settings: SiteSettings) -> SiteSettingsRead:
    return SiteSettingsRead(
        id=site_settings.id,
        site_name=site_settings.site_name,
        logo_path=site_settings.logo_path,
        primary_font=site_settings.primary_font,
        heading_font=site_settings.heading_font,
        theme=site_settings.theme_json,
        default_seo_title=site_settings.default_seo_title,
        default_seo_description=site_settings.default_seo_description,
        footer_text=site_settings.footer_text,
        updated_at=site_settings.updated_at,
    )


def get_or_create_site_settings(db: Session) -> SiteSettings:
    site_settings = db.get(SiteSettings, 1)
    if site_settings is None:
        site_settings = SiteSettings(id=1, site_name="")
        db.add(site_settings)
        db.commit()
        db.refresh(site_settings)
    return site_settings


def update_site_settings(db: Session, payload: SiteSettingsUpdate) -> SiteSettingsRead:
    site_settings = get_or_create_site_settings(db)
    site_settings.site_name = payload.site_name
    site_settings.logo_path = payload.logo_path
    site_settings.primary_font = payload.primary_font
    site_settings.heading_font = payload.heading_font
    site_settings.theme_json = payload.theme
    site_settings.default_seo_title = payload.default_seo_title
    site_settings.default_seo_description = payload.default_seo_description
    site_settings.footer_text = payload.footer_text
    db.commit()
    db.refresh(site_settings)
    return _serialize_site_settings(site_settings)


def read_site_settings(db: Session) -> SiteSettingsRead:
    return _serialize_site_settings(get_or_create_site_settings(db))
