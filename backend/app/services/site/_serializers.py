from __future__ import annotations

from app.models import SiteSettings
from app.schemas.site import SiteSettingsRead, SiteTheme


def serialize_site(site: SiteSettings) -> SiteSettingsRead:
    theme = (
        SiteTheme.model_validate(site.theme_json)
        if isinstance(site.theme_json, dict)
        else None
    )

    return SiteSettingsRead(
        id=site.id,
        site_name=site.site_name,
        site_name_font=site.site_name_font,
        logo_path=site.logo_path,
        primary_font=site.primary_font,
        theme=theme,
        default_seo_title=site.default_seo_title,
        default_seo_description=site.default_seo_description,
        updated_at=site.updated_at,
    )

