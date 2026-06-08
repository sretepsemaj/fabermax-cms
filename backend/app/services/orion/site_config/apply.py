from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.orion import OrionSitePatchChange, OrionSitePatchProposal, OrionSiteProposal, OrionSiteSummary
from app.schemas.site_config import (
    SiteBrand,
    SiteConfigRead,
    SiteConfigUpdate,
    SiteIdentity,
    SiteSeoDefaults,
    SiteTheme,
)
from app.services.orion.site_config.patch import patch_site_config_from_proposal
from app.services.orion.site_config.proposal import site_config_patch_payload
from app.services.orion.site_config.summary_state import current_site_config_summary_data, site_config_summary_from_data
from app.services.site_config.commands import update_site_config
from app.services.site_config.queries import get_site_config


def apply_site_config_proposal(
    db: Session,
    proposal: OrionSiteProposal,
) -> SiteConfigRead:
    if proposal.apply_mode == "patch":
        return _apply_site_config_patch_mode(db, proposal)

    return _apply_site_config_put_mode(db, proposal)


def _apply_site_config_put_mode(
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


def _apply_site_config_patch_mode(
    db: Session,
    proposal: OrionSiteProposal,
) -> SiteConfigRead:
    current = get_site_config(db)
    current_summary_data = current_site_config_summary_data(_summary_from_site_config_read(current))
    patch_payload = site_config_patch_payload(
        _proposal_summary_for_patch(proposal, current_summary_data),
        _patch_changes_for_proposal(proposal, current_summary_data),
    )
    return patch_site_config_from_proposal(
        db,
        OrionSitePatchProposal(
            changes=[],
            agent_notes=proposal.agent_notes,
            metadata={
                "site_config_patch": patch_payload,
                "apply_mode": "patch",
                "source": "post_proposal_apply",
            },
        ),
    )


def apply_site_patch_proposal(
    db: Session,
    patch: OrionSitePatchProposal,
) -> SiteConfigRead:
    return patch_site_config_from_proposal(db, patch)


# Compatibility alias during site_config normalization.
apply_site_proposal = apply_site_config_proposal


def _summary_from_site_config_read(current: SiteConfigRead) -> OrionSiteSummary:
    return OrionSiteSummary(
        site_name=current.identity.site_name,
        logo_preference="has_logo" if current.identity.logo_path else "no_logo",
        font_preference=current.theme.primary_font or "",
        seo_title=current.seo_defaults.title or "",
        seo_description=current.seo_defaults.description or "",
        color_preferences=[],
        style_words=[],
        corner_style="soft",
    )


def _proposal_summary_for_patch(
    proposal: OrionSiteProposal,
    current_summary_data: dict[str, object],
) -> OrionSiteSummary:
    merged = dict(current_summary_data)
    if proposal.site_name:
        merged["site_name"] = proposal.site_name
    if proposal.logo_path is None and proposal.metadata.get("active_card_key") == "branding":
        merged["logo_preference"] = "no_logo"
    elif proposal.logo_path:
        merged["logo_preference"] = "has_logo"
    if proposal.primary_font:
        merged["font_preference"] = proposal.primary_font
    if proposal.default_seo_title is not None:
        merged["seo_title"] = proposal.default_seo_title
    if proposal.default_seo_description is not None:
        merged["seo_description"] = proposal.default_seo_description
    return site_config_summary_from_data(merged)


def _patch_changes_for_proposal(
    proposal: OrionSiteProposal,
    current_summary_data: dict[str, object],
) -> list[OrionSitePatchChange]:
    changes: list[OrionSitePatchChange] = []

    current_site_name = current_summary_data.get("site_name")
    current_font_preference = current_summary_data.get("font_preference")
    current_seo_title = current_summary_data.get("seo_title")
    current_seo_description = current_summary_data.get("seo_description")
    current_logo_preference = current_summary_data.get("logo_preference")

    site_name_value = current_site_name if isinstance(current_site_name, str) else None
    font_preference_value = current_font_preference if isinstance(current_font_preference, str) else None
    seo_title_value = current_seo_title if isinstance(current_seo_title, str) else None
    seo_description_value = current_seo_description if isinstance(current_seo_description, str) else None
    logo_preference_value = current_logo_preference if isinstance(current_logo_preference, str) else None

    if proposal.site_name and proposal.site_name != current_site_name:
        changes.append(
            OrionSitePatchChange(
                field="site_name",
                label="Site name",
                current_value=site_name_value,
                suggested_value=proposal.site_name,
                reason="Apply site name from Orion proposal.",
            )
        )
    if proposal.primary_font and proposal.primary_font != current_font_preference:
        changes.append(
            OrionSitePatchChange(
                field="font_preference",
                label="Font",
                current_value=font_preference_value,
                suggested_value=proposal.primary_font,
                reason="Apply typography from Orion proposal.",
            )
        )
    if proposal.default_seo_title is not None and proposal.default_seo_title != current_seo_title:
        changes.append(
            OrionSitePatchChange(
                field="seo_title",
                label="SEO title",
                current_value=seo_title_value,
                suggested_value=proposal.default_seo_title,
                reason="Apply SEO title from Orion proposal.",
            )
        )
    if (
        proposal.default_seo_description is not None
        and proposal.default_seo_description != current_seo_description
    ):
        changes.append(
            OrionSitePatchChange(
                field="seo_description",
                label="Search description",
                current_value=seo_description_value,
                suggested_value=proposal.default_seo_description,
                reason="Apply SEO description from Orion proposal.",
            )
        )
    if proposal.logo_path is None and proposal.metadata.get("active_card_key") == "branding":
        changes.append(
            OrionSitePatchChange(
                field="logo_preference",
                label="Logo",
                current_value=logo_preference_value,
                suggested_value="no_logo",
                reason="Apply branding logo preference from Orion proposal.",
            )
        )

    return changes
