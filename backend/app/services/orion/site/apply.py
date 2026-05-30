from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.orion import OrionSiteProposal
from app.schemas.site import SiteSettingsRead, SiteSettingsUpdate
from app.services.site.commands import update_site_settings
from app.services.site.queries import get_site_settings


def apply_site_proposal(
    db: Session,
    proposal: OrionSiteProposal,
) -> SiteSettingsRead:
    current = get_site_settings(db)

    payload = SiteSettingsUpdate(
        site_name=proposal.site_name or current.site_name,
        site_name_font=proposal.site_name_font if proposal.site_name_font is not None else current.site_name_font,
        logo_path=proposal.logo_path if proposal.logo_path is not None else current.logo_path,
        primary_font=proposal.primary_font if proposal.primary_font is not None else current.primary_font,
        theme=proposal.theme if proposal.theme is not None else current.theme,
        default_seo_title=proposal.default_seo_title
        if proposal.default_seo_title is not None
        else current.default_seo_title,
        default_seo_description=proposal.default_seo_description
        if proposal.default_seo_description is not None
        else current.default_seo_description,
    )

    return update_site_settings(db, payload)
