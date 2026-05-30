from __future__ import annotations

import re

from sqlalchemy.orm import Session

from app.schemas.orion import OrionSiteProposal, OrionSiteSummary
from app.schemas.site import SiteSettingsRead, SiteSettingsUpdate, SiteTheme, SiteThemeColors, SiteThemeRadius
from app.services.orion.site.catalog import SITE_SETTINGS_FIELD_CATALOG
from app.services.site.commands import update_site_settings
from app.services.site.queries import get_site_settings


def _radius_for_summary(summary: OrionSiteSummary) -> str:
    corner_catalog = SITE_SETTINGS_FIELD_CATALOG["corner_style"]
    mapping = corner_catalog["system_mapping"]
    corner_style = summary.corner_style if summary.corner_style in mapping else corner_catalog["default"]
    return str(mapping[corner_style])


def _theme_for_summary(summary: OrionSiteSummary) -> SiteTheme:
    words = {word.lower() for word in summary.style_words}
    colors = {color.lower() for color in summary.color_preferences}

    bg = "#ffffff"
    panel = "#f7f7f4"
    text = "#1f2933"
    muted = "#667085"
    border = "#d8d6cf"
    button_bg = "#1f2933"
    button_text = "#ffffff"

    if "cream" in colors:
        bg = "#fbfaf5"
        panel = "#f1eee6"
    if "black" in colors:
        text = "#111111"
        button_bg = "#111111"
    if "gold" in colors:
        border = "#c9a646"
        button_bg = "#8a6a16"
    if "silver" in colors or "gray" in colors or "grey" in colors:
        panel = "#f3f4f6"
        border = "#c7cbd1"
    if "blue" in colors:
        button_bg = "#1d4ed8"
        border = "#93c5fd"
    if "red" in colors:
        button_bg = "#b91c1c"
        border = "#fca5a5"
    if "blue" in colors and "red" in colors:
        button_bg = "#1d4ed8"
        button_text = "#ffffff"
        border = "#b91c1c"
        panel = "#f8fafc"
    if "warm" in words or "elegant" in words:
        panel = "#f6f1ea"
        border = "#d6c7b8"

    return SiteTheme(
        colors=SiteThemeColors(
            bg=bg,
            panel=panel,
            text=text,
            text_muted=muted,
            border=border,
            border_soft=border,
            button_bg=button_bg,
            button_bg_hover=text,
            button_text=button_text,
            button_text_hover=button_text,
        ),
        radius=SiteThemeRadius(
            card=_radius_for_summary(summary),
            button=_radius_for_summary(summary),
            input=_radius_for_summary(summary),
        ),
    )


def _primary_font_for_summary(summary: OrionSiteSummary) -> str | None:
    font_preference = summary.font_preference.strip()
    font_key = font_preference.lower()
    if font_key == "serif":
        return "Georgia, serif"
    if font_key == "script":
        return "Georgia, serif"
    if font_key == "sans-serif":
        return "Inter, system-ui, sans-serif"
    if font_key in {"unknown", "none", "not sure yet"}:
        return None
    if re.fullmatch(r"[A-Za-z][A-Za-z0-9 ',-]{0,60}", font_preference):
        return f"{font_preference}, system-ui, sans-serif"
    return None


def _agent_notes_for_summary(summary: OrionSiteSummary) -> str:
    parts = [
        f"Site name: {summary.site_name}" if summary.site_name else "",
        f"Description: {summary.short_description}" if summary.short_description else "",
        f"Style: {', '.join(summary.style_words)}" if summary.style_words else "",
        f"Colors: {', '.join(summary.color_preferences)}" if summary.color_preferences else "",
        f"Font preference: {summary.font_preference}" if summary.font_preference else "",
        f"Corner style: {summary.corner_style}" if summary.corner_style else "",
    ]
    return "Use this confirmed Orion site context for global branding and SEO. " + "; ".join(
        part for part in parts if part
    )


def propose_site_from_summary(summary: OrionSiteSummary) -> OrionSiteProposal:
    primary_font = _primary_font_for_summary(summary)

    return OrionSiteProposal(
        site_name=summary.site_name,
        site_name_font=primary_font,
        logo_path=None,
        primary_font=primary_font,
        theme=_theme_for_summary(summary),
        default_seo_title=summary.seo_title or summary.site_name,
        default_seo_description=summary.seo_description or summary.short_description,
        agent_notes=_agent_notes_for_summary(summary),
        metadata={
            "orion_summary": summary.model_dump(),
            "logo_preference": summary.logo_preference,
            "corner_style": summary.corner_style,
        },
    )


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
