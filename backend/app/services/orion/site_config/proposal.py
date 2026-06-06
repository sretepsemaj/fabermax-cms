from __future__ import annotations

import re
from typing import Any

from app.schemas.orion import OrionSitePatchChange, OrionSiteProposal, OrionSiteSummary
from app.schemas.site_config import SiteTheme, SiteThemeColors, SiteThemeRadius
from app.services.orion.text import string_value


CORNER_STYLE_RADIUS = {
    "square": "0px",
    "soft": "8px",
    "rounded": "16px",
}


def radius_for_site_config_summary(summary: OrionSiteSummary) -> str:
    corner_style = summary.corner_style if summary.corner_style in CORNER_STYLE_RADIUS else "soft"
    return CORNER_STYLE_RADIUS[corner_style]


def theme_for_site_config_summary(summary: OrionSiteSummary) -> SiteTheme:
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

    radius = radius_for_site_config_summary(summary)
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
            card=radius,
            button=radius,
            input=radius,
        ),
    )


def primary_font_for_site_config_summary(summary: OrionSiteSummary) -> str | None:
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


def propose_site_config_from_summary(
    summary: OrionSiteSummary,
    *,
    active_card_key: str | None = None,
    card_summary: dict[str, Any] | None = None,
) -> OrionSiteProposal:
    card_data = card_summary or {}

    site_name_font = None
    if active_card_key == "branding":
        site_name_font = string_value(card_data.get("site_name_font")) or None

    logo_path = None
    if active_card_key == "branding":
        logo_path = string_value(card_data.get("logo_path")) or None

    primary_font = None
    if active_card_key == "typography":
        primary_font = string_value(card_data.get("primary_font")) or None
    if primary_font is None and active_card_key != "branding":
        primary_font = primary_font_for_site_config_summary(summary)

    return OrionSiteProposal(
        site_name=summary.site_name,
        site_name_font=site_name_font,
        logo_path=logo_path,
        primary_font=primary_font,
        theme=theme_for_site_config_summary(summary),
        default_seo_title=summary.seo_title or None,
        default_seo_description=(summary.seo_description or summary.short_description) or None,
        agent_notes="",
        apply_mode="patch",
        metadata={
            "apply_mode": "patch",
            "active_card_key": active_card_key,
            "card_summary": card_data,
            "missing_fields": list(summary.missing_fields),
        },
    )


def site_config_patch_payload(
    summary: OrionSiteSummary,
    changes: list[OrionSitePatchChange],
) -> dict[str, object | None]:
    patch_fields = {change.field for change in changes}
    payload: dict[str, object | None] = {}

    if "site_name" in patch_fields and summary.site_name:
        payload["site_name"] = summary.site_name
    if "font_preference" in patch_fields:
        primary_font = primary_font_for_site_config_summary(summary)
        if primary_font is not None:
            payload["primary_font"] = primary_font
            payload["site_name_font"] = primary_font
    if "logo_preference" in patch_fields and summary.logo_preference == "no_logo":
        payload["logo_path"] = None
    if patch_fields.intersection({"color_preferences", "style_words", "corner_style"}):
        payload["theme"] = theme_for_site_config_summary(summary).model_dump(exclude_none=True)
    if "seo_title" in patch_fields:
        payload["default_seo_title"] = summary.seo_title
    if "seo_description" in patch_fields or "short_description" in patch_fields:
        payload["default_seo_description"] = summary.seo_description or summary.short_description

    return payload
