from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.orion import OrionSiteProposal
from app.schemas.site_config import (
    SiteBrand,
    SiteConfigRead,
    SiteConfigUpdate,
    SiteIdentity,
    SiteSeoDefaults,
    SiteTheme,
)
from app.services.site_config.commands import update_site_config
from app.services.site_config.queries import get_site_config


def post_site_config_from_proposal(
    db: Session,
    proposal: OrionSiteProposal,
) -> SiteConfigRead:
    current = get_site_config(db)
    proposed_theme = proposal.theme

    payload = SiteConfigUpdate(
        identity=SiteIdentity(
            site_name=proposal.site_name or current.identity.site_name,
            logo_path=proposal.logo_path
            if proposal.logo_path is not None
            else current.identity.logo_path,
            logo_alt_text=proposal.site_name
            or current.identity.logo_alt_text
            or current.identity.site_name,
        ),
        brand=SiteBrand(
            site_name_font=proposal.site_name_font
            if proposal.site_name_font is not None
            else current.brand.site_name_font,
        ),
        theme=SiteTheme(
            preset_key=proposed_theme.preset_key
            if proposed_theme is not None
            else current.theme.preset_key,
            primary_font=proposal.primary_font
            if proposal.primary_font is not None
            else current.theme.primary_font,
            colors=proposed_theme.colors
            if proposed_theme is not None and proposed_theme.colors is not None
            else current.theme.colors,
            layout=proposed_theme.layout
            if proposed_theme is not None and proposed_theme.layout is not None
            else current.theme.layout,
            radius=proposed_theme.radius
            if proposed_theme is not None and proposed_theme.radius is not None
            else current.theme.radius,
        ),
        seo_defaults=SiteSeoDefaults(
            title=proposal.default_seo_title
            if proposal.default_seo_title is not None
            else current.seo_defaults.title,
            description=proposal.default_seo_description
            if proposal.default_seo_description is not None
            else current.seo_defaults.description,
        ),
    )

    return update_site_config(db, payload)
