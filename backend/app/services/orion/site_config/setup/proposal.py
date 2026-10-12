from __future__ import annotations

import re
from typing import Any, TypedDict

from app.core.logging import append_orion_runtime_event
from app.schemas.orion import OrionSiteProposal, OrionSiteSummary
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
from app.services.orion.site_config.cards import summarize_site_config_card
from app.services.orion.site_config.page_context import get_site_config_context
from app.services.orion.site_config.summary_state import merge_site_config_summary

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



def propose_site_config_post(
    *,
    admin_message: str,
    current_summary: OrionSiteSummary | dict[str, object] | None = None,
    domain_key: str | None = None,
    card_key: str | None = None,
    topic: str | None = None,
    proposal_task: str | None = None,
    current_card_draft: dict[str, object] | None = None,
    request_id: str | None = None,
    workflow_id: str | None = None,
) -> tuple[OrionSiteSummary, OrionSiteProposal]:
    context = get_site_config_context()
    resolved_card_key = card_key or "branding"
    card_summary = summarize_site_config_card(
        resolved_card_key,
        admin_message=admin_message,
        current_card_draft=current_card_draft,
        context=context,
        topic=topic,
        proposal_task=proposal_task,
    )
    _log_site_config_proposal_payload(
        admin_message=admin_message,
        domain_key=domain_key or "site_config",
        card_key=resolved_card_key,
        topic=topic,
        proposal_task=proposal_task,
        current_card_draft=current_card_draft,
        card_summary=card_summary,
        request_id=request_id,
        workflow_id=workflow_id,
    )
    merged_summary = merge_site_config_summary(current_summary, card_summary)
    merged_summary.context = context
    proposal = propose_site_config_from_summary(
        merged_summary,
        active_card_key=resolved_card_key,
        card_summary=_card_summary_data(card_summary),
    )
    _log_site_config_proposal_event(
        admin_message=admin_message,
        current_summary=current_summary,
        domain_key=domain_key or "site_config",
        card_key=resolved_card_key,
        topic=topic,
        proposal_task=proposal_task,
        current_card_draft=current_card_draft,
        merged_summary=merged_summary,
        proposal=proposal,
        request_id=request_id,
        workflow_id=workflow_id,
    )
    return merged_summary, proposal



def _log_site_config_proposal_payload(
    *,
    admin_message: str,
    domain_key: str,
    card_key: str,
    topic: str | None,
    proposal_task: str | None,
    current_card_draft: dict[str, object] | None,
    card_summary: OrionSiteSummary,
    request_id: str | None,
    workflow_id: str | None,
) -> None:
    try:
        model_input = card_summary.model_input if isinstance(card_summary.model_input, dict) else {}
        append_orion_runtime_event(
            domain="site_config",
            flow="setup",
            step="proposal",
            layer="payload",
            event_type="proposal.payload.service",
            request_id=request_id,
            workflow_id=workflow_id,
            card_key=card_key,
            input_data={
                "message": admin_message,
                "domain_key": domain_key,
                "card_key": card_key,
                "topic": topic,
                "proposal_task": proposal_task,
                "current_card_draft": current_card_draft,
            },
            context={
                "task": model_input.get("task"),
            },
            output_data={
                "model_input": model_input,
            },
        )
    except Exception:  # noqa: BLE001 - best-effort telemetry must not interrupt a request.
        return



def _log_site_config_proposal_event(
    *,
    admin_message: str,
    current_summary: OrionSiteSummary | dict[str, object] | None,
    domain_key: str,
    card_key: str,
    topic: str | None,
    proposal_task: str | None,
    current_card_draft: dict[str, object] | None,
    merged_summary: OrionSiteSummary,
    proposal: OrionSiteProposal,
    request_id: str | None,
    workflow_id: str | None,
) -> None:
    try:
        model_input = merged_summary.model_input if isinstance(merged_summary.model_input, dict) else {}
        model_meta = model_input.get("model")
        model = model_meta if isinstance(model_meta, dict) else {}
        append_orion_runtime_event(
            domain="site_config",
            flow="setup",
            step="proposal",
            layer="service",
            event_type="proposal.service.response",
            request_id=request_id,
            workflow_id=workflow_id,
            card_key=card_key,
            input_data={
                "message": admin_message,
                "domain_key": domain_key,
                "card_key": card_key,
                "topic": topic,
                "proposal_task": proposal_task,
                "current_card_draft": current_card_draft,
                "has_current_summary": bool(current_summary),
            },
            context={
                "task": model_input.get("task"),
                "active_card_key": model_input.get("card_key"),
                "current_location": {
                    "domain_key": domain_key,
                    "page_key": domain_key,
                },
            },
            output_data={
                "card_summary": model_input.get("card_summary"),
                "summary": merged_summary,
                "proposal": proposal,
                "model_status": merged_summary.model_status,
            },
            model={
                "provider": model.get("provider"),
                "name": model.get("name"),
            },
            metrics={
                "input_tokens": model.get("usage", {}).get("input_tokens", 0) if isinstance(model.get("usage"), dict) else 0,
                "output_tokens": model.get("usage", {}).get("output_tokens", 0) if isinstance(model.get("usage"), dict) else 0,
                "usage": model.get("usage", {}) if isinstance(model.get("usage"), dict) else {},
            },
        )
    except Exception:  # noqa: BLE001 - do not recursively report through a failed log sink.
        return



def _card_summary_data(card_summary: OrionSiteSummary) -> dict[str, Any]:
    model_input = card_summary.model_input
    if isinstance(model_input, dict):
        data = model_input.get("card_summary")
        if isinstance(data, dict):
            return data
    return {}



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
    brand_font = _brand_font_for_site_config_summary(summary)
    nav_font = _nav_font_for_site_config_summary(summary)

    return SiteTheme(
        preset_key=theme_mode,
        fonts=SiteThemeFonts(
            primary=primary_font,
            brand=brand_font,
            nav=nav_font,
        ),
        primary_font=None,
        colors=SiteThemeColors(
            page=page,
            header=header,
            footer=footer,
            button=button,
            bg=page.bg,
            panel=page.panel,
            text=page.text,
            text_muted=page.text_muted,
            border=None,
            border_soft=footer.border,
            button_bg=button.bg,
            button_bg_hover=button.bg_hover,
            button_text=button.text,
            button_text_hover=button.text_hover,
        ),
        layout=layout,
        radius=radius,
    )


def propose_site_config_from_summary(
    summary: OrionSiteSummary,
    *,
    active_card_key: str | None = None,
    card_summary: dict[str, Any] | None = None,
) -> OrionSiteProposal:
    theme = theme_for_site_config_summary(summary)
    primary_font = primary_font_for_site_config_summary(summary)
    brand_font = _brand_font_for_site_config_summary(summary)
    nav_font = _nav_font_for_site_config_summary(summary)
    site_name = _summary_text(summary, "site_name")
    logo_alt_text = _summary_text(summary, "logo_alt_text") or None
    logo_path = _summary_text(summary, "logo_path") or None
    seo_title = _summary_text(summary, "seo_title") or None
    seo_description = _summary_text(summary, "seo_description") or None

    summary_notes = [
        f"Site name: {site_name}" if site_name else "",
        f"Primary font: {primary_font}" if primary_font else "",
        f"Theme colors: {', '.join(summary.color_preferences)}" if summary.color_preferences else "",
    ]
    agent_notes = "Use these defaults across the site shell."
    extra = "; ".join(note for note in summary_notes if note)
    if extra:
        agent_notes = f"{agent_notes} {extra}"

    return OrionSiteProposal(
        site_name=site_name,
        logo_alt_text=logo_alt_text,
        site_name_font=brand_font,
        logo_path=logo_path,
        primary_font=primary_font,
        nav_font=nav_font,
        theme=theme,
        default_seo_title=seo_title,
        default_seo_description=seo_description,
        agent_notes=agent_notes,
        metadata={
            "active_card_key": active_card_key or "branding",
            "card_summary": card_summary or {},
            "orion_summary": summary.model_dump(mode="python"),
        },
    )
