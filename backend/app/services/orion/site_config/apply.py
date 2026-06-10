from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.orion import OrionSitePatchProposal, OrionSiteProposal, OrionSiteSummary
from app.schemas.site_config import (
    SiteBrand,
    SiteConfigRead,
    SiteConfigUpdate,
    SiteIdentity,
    SiteSeoDefaults,
    SiteTheme,
    SiteThemeColors,
    SiteThemeFonts,
)
from app.services.orion.site_config.patch import patch_site_config_from_proposal
from app.services.orion.site_config.summary_state import site_config_summary_from_data
from app.services.site_config.commands import update_site_config
from app.services.site_config.queries import get_site_config


def apply_site_config_proposal(
    db: Session,
    proposal: OrionSiteProposal,
) -> SiteConfigRead:
    current = get_site_config(db)
    summary = _summary_from_proposal_metadata(proposal)
    proposed_theme = proposal.theme

    payload = SiteConfigUpdate(
        identity=SiteIdentity(
            site_name=proposal.site_name or current.identity.site_name,
            logo_path=_identity_logo_path(current, proposal, summary),
            logo_alt_text=_identity_logo_alt_text(current, proposal),
        ),
        brand=SiteBrand(
            site_name_font=_brand_site_name_font(current, proposal, summary),
        ),
        theme=SiteTheme(
            preset_key=_theme_preset_key(current, proposed_theme, summary),
            fonts=_theme_fonts(current, proposal, summary),
            primary_font=_theme_primary_font(current, proposal, summary),
            colors=_theme_colors(current, proposed_theme, summary),
            layout=_theme_layout(current, proposed_theme, summary),
            radius=_theme_radius(current, proposed_theme, summary),
        ),
        seo_defaults=SiteSeoDefaults(
            title=_seo_title(current, proposal, summary),
            description=_seo_description(current, proposal, summary),
        ),
    )

    return update_site_config(db, payload)


def apply_site_patch_proposal(
    db: Session,
    patch: OrionSitePatchProposal,
) -> SiteConfigRead:
    return patch_site_config_from_proposal(db, patch)


# Compatibility alias during site_config normalization.
apply_site_proposal = apply_site_config_proposal


def _summary_from_proposal_metadata(proposal: OrionSiteProposal) -> OrionSiteSummary | None:
    summary_data = proposal.metadata.get("orion_summary")
    if not isinstance(summary_data, dict):
        return None
    return site_config_summary_from_data(summary_data)



def _summary_text(summary: OrionSiteSummary | None, field_name: str) -> str:
    if summary is None:
        return ""
    value = getattr(summary, field_name, "")
    return value.strip() if isinstance(value, str) else ""



def _summary_list(summary: OrionSiteSummary | None, field_name: str) -> list[str]:
    if summary is None:
        return []
    value = getattr(summary, field_name, [])
    if not isinstance(value, list):
        return []
    return [item.strip() for item in value if isinstance(item, str) and item.strip()]



def _identity_logo_path(current: SiteConfigRead, proposal: OrionSiteProposal, summary: OrionSiteSummary | None) -> str | None:
    if _summary_text(summary, "logo_preference") == "no_logo":
        return None
    if proposal.logo_path is not None:
        return proposal.logo_path
    return current.identity.logo_path



def _identity_logo_alt_text(current: SiteConfigRead, proposal: OrionSiteProposal) -> str | None:
    if proposal.logo_alt_text is not None:
        return proposal.logo_alt_text
    if proposal.site_name:
        return proposal.site_name
    return current.identity.logo_alt_text or current.identity.site_name



def _brand_site_name_font(current: SiteConfigRead, proposal: OrionSiteProposal, summary: OrionSiteSummary | None) -> str | None:
    proposal_fonts = proposal.theme.fonts if proposal.theme is not None else None
    if proposal_fonts is not None and proposal_fonts.brand is not None and _typography_changed(summary):
        return proposal_fonts.brand
    if proposal.site_name_font is not None:
        return proposal.site_name_font
    if _summary_text(summary, "brand_font"):
        return current.theme.fonts.brand if current.theme.fonts is not None and current.theme.fonts.brand else _summary_text(summary, "brand_font")
    if _summary_text(summary, "site_name_font"):
        return _summary_text(summary, "site_name_font")
    return current.brand.site_name_font



def _theme_preset_key(current: SiteConfigRead, proposed_theme: SiteTheme | None, summary: OrionSiteSummary | None) -> str | None:
    if _theme_changed(summary) and proposed_theme is not None:
        return proposed_theme.preset_key
    return current.theme.preset_key



def _theme_fonts(current: SiteConfigRead, proposal: OrionSiteProposal, summary: OrionSiteSummary | None) -> SiteThemeFonts | None:
    current_fonts = current.theme.fonts or SiteThemeFonts(
        primary=current.theme.primary_font,
        brand=current.brand.site_name_font,
        nav=current.theme.primary_font,
    )
    proposal_fonts = proposal.theme.fonts if proposal.theme is not None else None

    if proposal_fonts is not None and _typography_changed(summary):
        return SiteThemeFonts(
            primary=proposal_fonts.primary or current_fonts.primary,
            brand=proposal_fonts.brand or current_fonts.brand or current.brand.site_name_font,
            nav=proposal_fonts.nav or current_fonts.nav or proposal_fonts.primary or current_fonts.primary,
        )

    return current_fonts



def _theme_primary_font(current: SiteConfigRead, proposal: OrionSiteProposal, summary: OrionSiteSummary | None) -> str | None:
    proposal_fonts = proposal.theme.fonts if proposal.theme is not None else None
    if proposal_fonts is not None and proposal_fonts.primary is not None and _typography_changed(summary):
        return proposal_fonts.primary
    if proposal.primary_font is not None and (
        _summary_text(summary, "primary_font") or _summary_text(summary, "font_preference")
    ):
        return proposal.primary_font
    return current.theme.primary_font



def _theme_colors(current: SiteConfigRead, proposed_theme: SiteTheme | None, summary: OrionSiteSummary | None) -> SiteThemeColors | None:
    if proposed_theme is not None and _theme_changed(summary):
        return proposed_theme.colors
    return current.theme.colors



def _theme_layout(current: SiteConfigRead, proposed_theme: SiteTheme | None, summary: OrionSiteSummary | None):
    if proposed_theme is not None and (
        _summary_text(summary, "container_width") or _summary_text(summary, "content_width")
    ):
        return proposed_theme.layout
    return current.theme.layout



def _theme_radius(current: SiteConfigRead, proposed_theme: SiteTheme | None, summary: OrionSiteSummary | None):
    if proposed_theme is not None and (
        _summary_text(summary, "card_radius")
        or _summary_text(summary, "button_radius")
        or _summary_text(summary, "input_radius")
        or _summary_text(summary, "corner_style")
    ):
        return proposed_theme.radius
    return current.theme.radius



def _seo_title(current: SiteConfigRead, proposal: OrionSiteProposal, summary: OrionSiteSummary | None) -> str | None:
    if proposal.default_seo_title is not None and _summary_text(summary, "seo_title"):
        return proposal.default_seo_title
    return current.seo_defaults.title



def _seo_description(current: SiteConfigRead, proposal: OrionSiteProposal, summary: OrionSiteSummary | None) -> str | None:
    if proposal.default_seo_description is not None and (
        _summary_text(summary, "seo_description") or _summary_text(summary, "short_description")
    ):
        return proposal.default_seo_description
    return current.seo_defaults.description



def _typography_changed(summary: OrionSiteSummary | None) -> bool:
    return bool(
        _summary_text(summary, "primary_font")
        or _summary_text(summary, "font_preference")
        or _summary_text(summary, "brand_font")
        or _summary_text(summary, "nav_font")
        or _summary_text(summary, "site_name_font")
    )



def _theme_changed(summary: OrionSiteSummary | None) -> bool:
    return bool(
        _summary_text(summary, "primary_color")
        or _summary_text(summary, "accent_color")
        or _summary_text(summary, "theme_mode")
        or _summary_text(summary, "page_bg")
        or _summary_text(summary, "page_panel")
        or _summary_text(summary, "page_text")
        or _summary_text(summary, "page_text_muted")
        or _summary_text(summary, "page_border")
        or _summary_text(summary, "header_bg")
        or _summary_text(summary, "header_text")
        or _summary_text(summary, "header_border")
        or _summary_text(summary, "footer_bg")
        or _summary_text(summary, "footer_text")
        or _summary_text(summary, "footer_border")
        or _summary_text(summary, "button_bg")
        or _summary_text(summary, "button_bg_hover")
        or _summary_text(summary, "button_text")
        or _summary_text(summary, "button_text_hover")
        or _summary_list(summary, "color_preferences")
        or _summary_list(summary, "style_words")
    )
