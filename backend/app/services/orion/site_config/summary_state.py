from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteSummary
from app.services.orion.text import string_list, string_value

CARD_OWNED_TEXT_FIELDS: dict[str, tuple[str, ...]] = {
    "branding": ("site_name", "logo_path", "logo_alt_text"),
    "typography": ("primary_font", "brand_font", "nav_font"),
    "theme": (
        "primary_color",
        "accent_color",
        "theme_mode",
        "page_bg",
        "page_panel",
        "page_text",
        "page_text_muted",
        "page_border",
        "header_bg",
        "header_text",
        "header_border",
        "footer_bg",
        "footer_text",
        "footer_border",
        "button_bg",
        "button_bg_hover",
        "button_text",
        "button_text_hover",
    ),
    "components": (
        "container_width",
        "content_width",
        "card_radius",
        "button_radius",
        "input_radius",
        "corner_style",
    ),
    "seo": ("seo_title", "seo_description", "short_description"),
}

CARD_OWNED_LIST_FIELDS: dict[str, tuple[str, ...]] = {
    "theme": ("color_preferences", "style_words"),
}


def _summary_dict(value: OrionSiteSummary | dict[str, object] | None | Any) -> dict[str, object]:
    if value is None:
        return {}
    if isinstance(value, OrionSiteSummary):
        dumped = value.model_dump()
        return dumped if isinstance(dumped, dict) else {}
    return value if isinstance(value, dict) else {}


def _current_card_key(value: OrionSiteSummary | dict[str, object] | None | Any) -> str:
    summary_data = _summary_dict(value)
    model_input = summary_data.get("model_input")
    if isinstance(model_input, dict):
        return string_value(model_input.get("card_key"))
    return ""


def _card_owns_text_field(card_key: str, field_name: str) -> bool:
    return field_name in CARD_OWNED_TEXT_FIELDS.get(card_key, ())


def _card_owns_list_field(card_key: str, field_name: str) -> bool:
    return field_name in CARD_OWNED_LIST_FIELDS.get(card_key, ())


def _merge_text_field(
    previous_data: dict[str, object],
    next_data: dict[str, object],
    *,
    card_key: str,
    field_name: str,
    default: str = "",
) -> str:
    if _card_owns_text_field(card_key, field_name):
        return string_value(next_data.get(field_name))

    return string_value(next_data.get(field_name)) or string_value(previous_data.get(field_name)) or default


def _merge_list_field(
    previous_data: dict[str, object],
    next_data: dict[str, object],
    *,
    card_key: str,
    field_name: str,
) -> list[str]:
    if _card_owns_list_field(card_key, field_name):
        return string_list(next_data.get(field_name))

    next_value = string_list(next_data.get(field_name))
    return next_value or string_list(previous_data.get(field_name))


def compact_site_config_summary_context(
    value: OrionSiteSummary | dict[str, object] | None | Any,
) -> dict[str, object] | None:
    summary_data = _summary_dict(value)
    if not summary_data:
        return None

    site_name = string_value(summary_data.get("site_name"))
    short_description = string_value(summary_data.get("short_description"))
    logo_path = string_value(summary_data.get("logo_path"))
    logo_alt_text = string_value(summary_data.get("logo_alt_text"))
    brand_font = string_value(summary_data.get("brand_font")) or string_value(summary_data.get("site_name_font"))
    primary_font = string_value(summary_data.get("primary_font")) or string_value(summary_data.get("font_preference"))
    nav_font = string_value(summary_data.get("nav_font"))
    primary_color = string_value(summary_data.get("primary_color"))
    accent_color = string_value(summary_data.get("accent_color"))
    explicit_color_preferences = string_list(summary_data.get("color_preferences"))
    color_preferences = explicit_color_preferences or [color for color in [primary_color, accent_color] if color]
    corner_style = string_value(summary_data.get("corner_style"))

    return {
        "site_name": site_name,
        "short_description": short_description,
        "logo_preference": "has_logo" if logo_path else "no_logo",
        "logo_path": logo_path,
        "logo_alt_text": logo_alt_text,
        "site_name_font": brand_font,
        "brand_font": brand_font,
        "style_words": string_list(summary_data.get("style_words")),
        "color_preferences": color_preferences,
        "font_preference": primary_font,
        "primary_font": primary_font,
        "nav_font": nav_font,
        "primary_color": primary_color,
        "accent_color": accent_color,
        "theme_mode": string_value(summary_data.get("theme_mode")),
        "page_bg": string_value(summary_data.get("page_bg")),
        "page_panel": string_value(summary_data.get("page_panel")),
        "page_text": string_value(summary_data.get("page_text")),
        "page_text_muted": string_value(summary_data.get("page_text_muted")),
        "page_border": string_value(summary_data.get("page_border")),
        "header_bg": string_value(summary_data.get("header_bg")),
        "header_text": string_value(summary_data.get("header_text")),
        "header_border": string_value(summary_data.get("header_border")),
        "footer_bg": string_value(summary_data.get("footer_bg")),
        "footer_text": string_value(summary_data.get("footer_text")),
        "footer_border": string_value(summary_data.get("footer_border")),
        "button_bg": string_value(summary_data.get("button_bg")),
        "button_bg_hover": string_value(summary_data.get("button_bg_hover")),
        "button_text": string_value(summary_data.get("button_text")),
        "button_text_hover": string_value(summary_data.get("button_text_hover")),
        "corner_style": corner_style,
        "container_width": string_value(summary_data.get("container_width")),
        "content_width": string_value(summary_data.get("content_width")),
        "card_radius": string_value(summary_data.get("card_radius")),
        "button_radius": string_value(summary_data.get("button_radius")),
        "input_radius": string_value(summary_data.get("input_radius")),
        "seo_title": string_value(summary_data.get("seo_title")),
        "seo_description": string_value(summary_data.get("seo_description")),
        "missing_fields": string_list(summary_data.get("missing_fields")),
    }


def current_site_config_summary_data(current_summary: OrionSiteSummary | None) -> dict[str, object]:
    if current_summary is None:
        return {}
    return compact_site_config_summary_context(current_summary) or {}


def site_config_summary_from_data(
    summary_data: dict[str, object],
    *,
    admin_message: str = "",
    model_status: str = "not_configured",
    model_input: dict[str, object] | None = None,
) -> OrionSiteSummary:
    compact = compact_site_config_summary_context(summary_data) or {}
    return OrionSiteSummary(
        admin_message=admin_message,
        model_status=model_status,
        model_input=model_input or {},
        site_name=string_value(compact.get("site_name")),
        short_description=string_value(compact.get("short_description")),
        logo_preference="has_logo" if string_value(compact.get("logo_path")) else "no_logo",
        logo_path=string_value(compact.get("logo_path")),
        logo_alt_text=string_value(compact.get("logo_alt_text")),
        site_name_font=string_value(compact.get("brand_font")),
        brand_font=string_value(compact.get("brand_font")),
        style_words=string_list(compact.get("style_words")),
        color_preferences=string_list(compact.get("color_preferences")),
        font_preference=string_value(compact.get("primary_font")),
        primary_font=string_value(compact.get("primary_font")),
        nav_font=string_value(compact.get("nav_font")),
        primary_color=string_value(compact.get("primary_color")),
        accent_color=string_value(compact.get("accent_color")),
        theme_mode=string_value(compact.get("theme_mode")),
        page_bg=string_value(compact.get("page_bg")),
        page_panel=string_value(compact.get("page_panel")),
        page_text=string_value(compact.get("page_text")),
        page_text_muted=string_value(compact.get("page_text_muted")),
        page_border=string_value(compact.get("page_border")),
        header_bg=string_value(compact.get("header_bg")),
        header_text=string_value(compact.get("header_text")),
        header_border=string_value(compact.get("header_border")),
        footer_bg=string_value(compact.get("footer_bg")),
        footer_text=string_value(compact.get("footer_text")),
        footer_border=string_value(compact.get("footer_border")),
        button_bg=string_value(compact.get("button_bg")),
        button_bg_hover=string_value(compact.get("button_bg_hover")),
        button_text=string_value(compact.get("button_text")),
        button_text_hover=string_value(compact.get("button_text_hover")),
        corner_style=string_value(compact.get("corner_style")) or "soft",
        container_width=string_value(compact.get("container_width")),
        content_width=string_value(compact.get("content_width")),
        card_radius=string_value(compact.get("card_radius")),
        button_radius=string_value(compact.get("button_radius")),
        input_radius=string_value(compact.get("input_radius")),
        seo_title=string_value(compact.get("seo_title")),
        seo_description=string_value(compact.get("seo_description")),
        missing_fields=string_list(compact.get("missing_fields")),
    )


def merge_site_config_summary_data(
    previous: OrionSiteSummary | dict[str, object] | None,
    next_summary: OrionSiteSummary | dict[str, object] | None,
) -> dict[str, object]:
    previous_data = compact_site_config_summary_context(previous) or {}
    next_data = compact_site_config_summary_context(next_summary) or {}
    card_key = _current_card_key(next_summary)

    return {
        "site_name": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="site_name"),
        "short_description": _merge_text_field(
            previous_data,
            next_data,
            card_key=card_key,
            field_name="short_description",
        ),
        "logo_preference": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="logo_preference"),
        "logo_path": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="logo_path"),
        "logo_alt_text": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="logo_alt_text"),
        "site_name_font": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="site_name_font"),
        "brand_font": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="brand_font"),
        "style_words": _merge_list_field(previous_data, next_data, card_key=card_key, field_name="style_words"),
        "color_preferences": _merge_list_field(
            previous_data,
            next_data,
            card_key=card_key,
            field_name="color_preferences",
        ),
        "font_preference": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="font_preference"),
        "primary_font": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="primary_font"),
        "nav_font": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="nav_font"),
        "primary_color": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="primary_color"),
        "accent_color": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="accent_color"),
        "theme_mode": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="theme_mode"),
        "page_bg": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="page_bg"),
        "page_panel": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="page_panel"),
        "page_text": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="page_text"),
        "page_text_muted": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="page_text_muted"),
        "page_border": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="page_border"),
        "header_bg": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="header_bg"),
        "header_text": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="header_text"),
        "header_border": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="header_border"),
        "footer_bg": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="footer_bg"),
        "footer_text": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="footer_text"),
        "footer_border": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="footer_border"),
        "button_bg": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="button_bg"),
        "button_bg_hover": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="button_bg_hover"),
        "button_text": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="button_text"),
        "button_text_hover": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="button_text_hover"),
        "corner_style": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="corner_style", default="soft"),
        "container_width": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="container_width"),
        "content_width": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="content_width"),
        "card_radius": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="card_radius"),
        "button_radius": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="button_radius"),
        "input_radius": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="input_radius"),
        "seo_title": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="seo_title"),
        "seo_description": _merge_text_field(previous_data, next_data, card_key=card_key, field_name="seo_description"),
        "missing_fields": string_list(next_data.get("missing_fields"))
        if card_key
        else string_list(next_data.get("missing_fields")) or string_list(previous_data.get("missing_fields")),
    }


def merge_site_config_summary(
    previous: OrionSiteSummary | dict[str, object] | None,
    next_summary: OrionSiteSummary,
) -> OrionSiteSummary:
    merged_data = merge_site_config_summary_data(previous, next_summary)
    return OrionSiteSummary(
        admin_message=next_summary.admin_message,
        context=next_summary.context,
        model_status=next_summary.model_status,
        model_input=next_summary.model_input,
        site_name=string_value(merged_data.get("site_name")),
        short_description=string_value(merged_data.get("short_description")),
        logo_preference="has_logo" if string_value(merged_data.get("logo_path")) else "no_logo",
        logo_path=string_value(merged_data.get("logo_path")),
        logo_alt_text=string_value(merged_data.get("logo_alt_text")),
        site_name_font=string_value(merged_data.get("brand_font")),
        brand_font=string_value(merged_data.get("brand_font")),
        style_words=string_list(merged_data.get("style_words")),
        color_preferences=string_list(merged_data.get("color_preferences")),
        font_preference=string_value(merged_data.get("primary_font")),
        primary_font=string_value(merged_data.get("primary_font")),
        nav_font=string_value(merged_data.get("nav_font")),
        primary_color=string_value(merged_data.get("primary_color")),
        accent_color=string_value(merged_data.get("accent_color")),
        theme_mode=string_value(merged_data.get("theme_mode")),
        page_bg=string_value(merged_data.get("page_bg")),
        page_panel=string_value(merged_data.get("page_panel")),
        page_text=string_value(merged_data.get("page_text")),
        page_text_muted=string_value(merged_data.get("page_text_muted")),
        page_border=string_value(merged_data.get("page_border")),
        header_bg=string_value(merged_data.get("header_bg")),
        header_text=string_value(merged_data.get("header_text")),
        header_border=string_value(merged_data.get("header_border")),
        footer_bg=string_value(merged_data.get("footer_bg")),
        footer_text=string_value(merged_data.get("footer_text")),
        footer_border=string_value(merged_data.get("footer_border")),
        button_bg=string_value(merged_data.get("button_bg")),
        button_bg_hover=string_value(merged_data.get("button_bg_hover")),
        button_text=string_value(merged_data.get("button_text")),
        button_text_hover=string_value(merged_data.get("button_text_hover")),
        corner_style=string_value(merged_data.get("corner_style")) or "soft",
        container_width=string_value(merged_data.get("container_width")),
        content_width=string_value(merged_data.get("content_width")),
        card_radius=string_value(merged_data.get("card_radius")),
        button_radius=string_value(merged_data.get("button_radius")),
        input_radius=string_value(merged_data.get("input_radius")),
        seo_title=string_value(merged_data.get("seo_title")),
        seo_description=string_value(merged_data.get("seo_description")),
        missing_fields=string_list(merged_data.get("missing_fields")),
    )
