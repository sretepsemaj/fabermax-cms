from __future__ import annotations

from app.models import SiteSettings
from app.schemas.site import SiteSettingsRead, SiteTheme


def serialize_site_settings(site_settings: SiteSettings) -> SiteSettingsRead:
    theme = (
        SiteTheme.model_validate(site_settings.theme_json)
        if isinstance(site_settings.theme_json, dict)
        else None
    )

    return SiteSettingsRead(
        id=site_settings.id,
        site_name=site_settings.site_name,
        site_name_font=site_settings.site_name_font,
        logo_path=site_settings.logo_path,
        primary_font=site_settings.primary_font,
        theme=theme,
        default_seo_title=site_settings.default_seo_title,
        default_seo_description=site_settings.default_seo_description,
        updated_at=site_settings.updated_at,
    )

