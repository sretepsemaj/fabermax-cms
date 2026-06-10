from __future__ import annotations

import re
from typing import Any, TypedDict

from app.schemas.orion import OrionSitePatchChange, OrionSiteProposal, OrionSiteSummary
from app.schemas.site_config import (
    SiteTheme,
    SiteThemeButtonColors,
    SiteThemeColors,
    SiteThemeFonts,
    SiteThemeFooterColors,
    SiteThemeHeaderColors,
    SiteThemeLayout,
    SiteThemePageColors,
    SiteThemeRadius,
)
from app.services.orion.text import string_value


CORNER_STYLE_RADIUS = {
    "square": "0px",
    "soft": "8px",
    "rounded": "16px",
}


class ThemePalette(TypedDict):
    base: str
    hover: str
    soft: str


COLOR_PALETTES: dict[str, ThemePalette] = {
    "blue": {"base": "#1d4ed8", "hover": "#1e40af", "soft": "#dbeafe"},
    "red": {"base": "#dc2626", "hover": "#b91c1c", "soft": "#fee2e2"},
    "green": {"base": "#15803d", "hover": "#166534", "soft": "#dcfce7"},
    "yellow": {"base": "#ca8a04", "hover": "#a16207", "soft": "#fef9c3"},
    "gold": {"base": "#b45309", "hover": "#92400e", "soft": "#fef3c7"},
    "pink": {"base": "#db2777", "hover": "#be185d", "soft": "#fce7f3"},
    "purple": {"base": "#7e22ce", "hover": "#6b21a8", "soft": "#f3e8ff"},
    "orange": {"base": "#ea580c", "hover": "#c2410c", "soft": "#ffedd5"},
    "black": {"base": "#111827", "hover": "#030712", "soft": "#e5e7eb"},
    "gray": {"base": "#475569", "hover": "#334155", "soft": "#e2e8f0"},
    "grey": {"base": "#475569", "hover": "#334155", "soft": "#e2e8f0"},
}

DEFAULT_CONTAINER_WIDTH = "1120px"
DEFAULT_CONTENT_WIDTH = "720px"


def _summary_text(summary: OrionSiteSummary, field_name: str) -> str:
    value = getattr(summary, field_name, "")
    return value.strip() if isinstance(value, str) else ""


def _theme_color_value(summary: OrionSiteSummary, field_name: str, fallback_index: int | None = None) -> str:
    explicit = _summary_text(summary, field_name)
    if explicit:
        return explicit

    if fallback_index is None:
        return ""

    try:
        fallback_value = summary.color_preferences[fallback_index]
    except IndexError:
        return ""
    return fallback_value.strip() if isinstance(fallback_value, str) else ""


def _theme_mode(summary: OrionSiteSummary) -> str:
    mode = _summary_text(summary, "theme_mode").lower()
    return mode if mode in {"light", "dark"} else "light"


def _palette_for_color(value: str) -> ThemePalette:
    normalized = value.strip().lower()
    direct = COLOR_PALETTES.get(normalized)
    if direct:
        return direct
    if normalized.startswith("#"):
        return {"base": normalized, "hover": normalized, "soft": "#e2e8f0"}
    return COLOR_PALETTES["blue"]


def _radius_value(summary: OrionSiteSummary, field_name: str, *, fallback_style: str | None = None) -> str | None:
    explicit = _summary_text(summary, field_name)
    if explicit:
        return explicit
    if fallback_style is None:
        return None
    return CORNER_STYLE_RADIUS.get(fallback_style)


def _layout_for_site_config_summary(summary: OrionSiteSummary) -> SiteThemeLayout:
    container_width = _summary_text(summary, "container_width") or None
    content_width = _summary_text(summary, "content_width") or None
    return SiteThemeLayout(
        container_width=container_width,
        content_width=content_width,
    )


def _radius_for_site_config_summary(summary: OrionSiteSummary) -> SiteThemeRadius:
    fallback_style = _summary_text(summary, "corner_style") or "soft"
    return SiteThemeRadius(
        card=_radius_value(summary, "card_radius", fallback_style=fallback_style),
        button=_radius_value(summary, "button_radius", fallback_style=fallback_style),
        input=_radius_value(summary, "input_radius", fallback_style=fallback_style),
    )


def _resolved_primary_font(font_preference: str) -> str | None:
    font_value = font_preference.strip()
    font_key = font_value.lower()
    if font_key == "serif":
        return "Georgia, serif"
    if font_key == "script":
        return "Georgia, serif"
    if font_key == "sans-serif":
        return "Inter, system-ui, sans-serif"
    if font_key in {"unknown", "none", "not sure yet"}:
        return None
    if re.fullmatch(r"[A-Za-z][A-Za-z0-9 ',-]{0,60}", font_value):
        return f"{font_value}, system-ui, sans-serif"
    return None


def _resolved_optional_font(font_value: str) -> str | None:
    value = font_value.strip()
    if not value or value.lower() in {"unknown", "none", "not sure yet"}:
        return None
    return _resolved_primary_font(value)


def primary_font_for_site_config_summary(summary: OrionSiteSummary) -> str | None:
    font_preference = _summary_text(summary, "primary_font") or _summary_text(summary, "font_preference")
    return _resolved_primary_font(font_preference)


def _brand_font_for_site_config_summary(summary: OrionSiteSummary) -> str | None:
    explicit = _summary_text(summary, "brand_font") or _summary_text(summary, "site_name_font")
    return _resolved_optional_font(explicit)


def _nav_font_for_site_config_summary(summary: OrionSiteSummary) -> str | None:
    return _resolved_optional_font(_summary_text(summary, "nav_font"))


def _theme_palette_colors(summary: OrionSiteSummary) -> tuple[ThemePalette, ThemePalette, str]:
    primary_color = _theme_color_value(summary, "primary_color", fallback_index=0)
    accent_color = _theme_color_value(summary, "accent_color", fallback_index=1) or primary_color
    primary = _palette_for_color(primary_color or "blue")
    accent = _palette_for_color(accent_color or primary_color or "blue")
    return primary, accent, _theme_mode(summary)


def _page_colors_for_site_config_summary(summary: OrionSiteSummary) -> SiteThemePageColors:
    _primary, accent, theme_mode = _theme_palette_colors(summary)
    defaults = (
        {
            "bg": "#0f172a",
            "panel": "#111827",
            "text": "#f8fafc",
            "text_muted": "#cbd5e1",
            "border": accent["base"],
        }
        if theme_mode == "dark"
        else {
            "bg": "#ffffff",
            "panel": "#f8fafc",
            "text": "#0f172a",
            "text_muted": "#475569",
            "border": accent["base"],
        }
    )
    return SiteThemePageColors(
        bg=_summary_text(summary, "page_bg") or defaults["bg"],
        panel=_summary_text(summary, "page_panel") or defaults["panel"],
        text=_summary_text(summary, "page_text") or defaults["text"],
        text_muted=_summary_text(summary, "page_text_muted") or defaults["text_muted"],
        border=_summary_text(summary, "page_border") or defaults["border"],
    )


def _header_colors_for_site_config_summary(summary: OrionSiteSummary) -> SiteThemeHeaderColors:
    _primary, accent, theme_mode = _theme_palette_colors(summary)
    defaults = (
        {
            "bg": "#020617",
            "text": "#f8fafc",
            "border": accent["hover"],
        }
        if theme_mode == "dark"
        else {
            "bg": "#ffffff",
            "text": "#0f172a",
            "border": accent["soft"],
        }
    )
    return SiteThemeHeaderColors(
        bg=_summary_text(summary, "header_bg") or defaults["bg"],
        text=_summary_text(summary, "header_text") or defaults["text"],
        border=_summary_text(summary, "header_border") or defaults["border"],
    )


def _footer_colors_for_site_config_summary(summary: OrionSiteSummary) -> SiteThemeFooterColors:
    _primary, accent, theme_mode = _theme_palette_colors(summary)
    defaults = (
        {
            "bg": "#111827",
            "text": "#e2e8f0",
            "border": accent["base"],
        }
        if theme_mode == "dark"
        else {
            "bg": "#e2e8f0",
            "text": "#0f172a",
            "border": accent["soft"],
        }
    )
    return SiteThemeFooterColors(
        bg=_summary_text(summary, "footer_bg") or defaults["bg"],
        text=_summary_text(summary, "footer_text") or defaults["text"],
        border=_summary_text(summary, "footer_border") or defaults["border"],
    )


def _button_colors_for_site_config_summary(summary: OrionSiteSummary) -> SiteThemeButtonColors:
    primary, _accent, _theme_mode_value = _theme_palette_colors(summary)
    return SiteThemeButtonColors(
        bg=_summary_text(summary, "button_bg") or primary["base"],
        bg_hover=_summary_text(summary, "button_bg_hover") or primary["hover"],
        text=_summary_text(summary, "button_text") or "#ffffff",
        text_hover=_summary_text(summary, "button_text_hover") or "#ffffff",
    )


def theme_for_site_config_summary(summary: OrionSiteSummary) -> SiteTheme:
    theme_mode = _theme_mode(summary)
    page = _page_colors_for_site_config_summary(summary)
    header = _header_colors_for_site_config_summary(summary)
    footer = _footer_colors_for_site_config_summary(summary)
    button = _button_colors_for_site_config_summary(summary)
    layout = _layout_for_site_config_summary(summary)
    radius = _radius_for_site_config_summary(summary)
    primary_font = primary_font_for_site_config_summary(summary)
    brand_font = _brand_font_for_site_config_summary(summary) or primary_font
    nav_font = _nav_font_for_site_config_summary(summary) or primary_font

    return SiteTheme(
        preset_key=theme_mode,
        fonts=SiteThemeFonts(
            primary=primary_font,
            brand=brand_font,
            nav=nav_font,
        ),
        primary_font=primary_font,
        colors=SiteThemeColors(
            page=page,
            header=header,
            footer=footer,
            button=button,
            bg=page.bg,
            panel=page.panel,
            text=page.text,
            text_muted=page.text_muted,
            border=page.border,
            border_soft=header.border or footer.border,
            button_bg=button.bg,
            button_bg_hover=button.bg_hover,
            button_text=button.text,
            button_text_hover=button.text_hover,
        ),
        layout=layout,
        radius=radius,
    )


def _agent_notes_for_site_config(summary: OrionSiteSummary) -> str:
    parts = [
        f"Site name: {summary.site_name}" if summary.site_name else "",
        f"Primary font: {_summary_text(summary, 'primary_font') or _summary_text(summary, 'font_preference')}"
        if (_summary_text(summary, 'primary_font') or _summary_text(summary, 'font_preference'))
        else "",
        f"Brand font: {_summary_text(summary, 'brand_font')}" if _summary_text(summary, 'brand_font') else "",
        f"Nav font: {_summary_text(summary, 'nav_font')}" if _summary_text(summary, 'nav_font') else "",
        f"Theme colors: {', '.join(summary.color_preferences)}" if summary.color_preferences else "",
        f"Theme mode: {_theme_mode(summary)}" if _theme_mode(summary) else "",
    ]
    compact = [part for part in parts if part]
    if not compact:
        return "Use these Site Identity & Theme defaults as the shared baseline for page, header, and footer presentation until later domains override them."
    return (
        "Use these Site Identity & Theme defaults as the shared baseline for page, header, and footer presentation until later domains override them. "
        + "; ".join(compact)
    )


def propose_site_config_from_summary(
    summary: OrionSiteSummary,
    *,
    active_card_key: str | None = None,
    card_summary: dict[str, Any] | None = None,
) -> OrionSiteProposal:
    card_data = card_summary or {}

    logo_path = _summary_text(summary, "logo_path") or None
    logo_alt_text = _summary_text(summary, "logo_alt_text") or None
    if active_card_key == "branding":
        logo_path = string_value(card_data.get("logo_path")) or logo_path
        logo_alt_text = string_value(card_data.get("logo_alt_text")) or logo_alt_text

    theme = theme_for_site_config_summary(summary)
    primary_font = theme.primary_font
    site_name_font = theme.fonts.brand if theme.fonts else None
    nav_font = theme.fonts.nav if theme.fonts else None

    if active_card_key == "typography":
        primary_font = _resolved_primary_font(string_value(card_data.get("primary_font"))) or primary_font
        site_name_font = _resolved_optional_font(string_value(card_data.get("brand_font"))) or site_name_font or primary_font
        nav_font = _resolved_optional_font(string_value(card_data.get("nav_font"))) or nav_font or primary_font
        theme = theme.model_copy(
            update={
                "primary_font": primary_font,
                "fonts": SiteThemeFonts(
                    primary=primary_font,
                    brand=site_name_font,
                    nav=nav_font,
                ),
            }
        )

    return OrionSiteProposal(
        site_name=summary.site_name,
        logo_alt_text=logo_alt_text,
        site_name_font=site_name_font,
        logo_path=logo_path,
        primary_font=primary_font,
        nav_font=nav_font,
        theme=theme,
        default_seo_title=summary.seo_title or None,
        default_seo_description=(summary.seo_description or summary.short_description) or None,
        agent_notes=_agent_notes_for_site_config(summary),
        apply_mode="put",
        metadata={
            "apply_mode": "put",
            "active_card_key": active_card_key,
            "card_summary": card_data,
            "missing_fields": list(summary.missing_fields),
            "orion_summary": summary.model_dump(mode="python"),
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
    if "logo_preference" in patch_fields and summary.logo_preference == "no_logo":
        payload["logo_path"] = None
    if patch_fields.intersection({"color_preferences", "style_words", "corner_style"}):
        payload["theme"] = theme_for_site_config_summary(summary).model_dump(exclude_none=True)
    if "seo_title" in patch_fields:
        payload["default_seo_title"] = summary.seo_title
    if "seo_description" in patch_fields or "short_description" in patch_fields:
        payload["default_seo_description"] = summary.seo_description or summary.short_description

    return payload
