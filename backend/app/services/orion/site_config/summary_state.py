from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteSummary
from app.services.orion.text import string_list, string_value


def _summary_dict(value: OrionSiteSummary | dict[str, object] | None | Any) -> dict[str, object]:
    if value is None:
        return {}
    if isinstance(value, OrionSiteSummary):
        dumped = value.model_dump()
        return dumped if isinstance(dumped, dict) else {}
    return value if isinstance(value, dict) else {}


def compact_site_config_summary_context(
    value: OrionSiteSummary | dict[str, object] | None | Any,
) -> dict[str, object] | None:
    summary_data = _summary_dict(value)
    if not summary_data:
        return None

    return {
        "site_name": string_value(summary_data.get("site_name")),
        "short_description": string_value(summary_data.get("short_description")),
        "logo_preference": string_value(summary_data.get("logo_preference")),
        "style_words": string_list(summary_data.get("style_words")),
        "color_preferences": string_list(summary_data.get("color_preferences")),
        "font_preference": string_value(summary_data.get("font_preference")),
        "corner_style": string_value(summary_data.get("corner_style")),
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
        logo_preference=string_value(compact.get("logo_preference")),
        style_words=string_list(compact.get("style_words")),
        color_preferences=string_list(compact.get("color_preferences")),
        font_preference=string_value(compact.get("font_preference")),
        corner_style=string_value(compact.get("corner_style")) or "soft",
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

    return {
        "site_name": string_value(next_data.get("site_name")) or string_value(previous_data.get("site_name")),
        "short_description": string_value(next_data.get("short_description"))
        or string_value(previous_data.get("short_description")),
        "logo_preference": string_value(next_data.get("logo_preference"))
        or string_value(previous_data.get("logo_preference")),
        "style_words": string_list(next_data.get("style_words")) or string_list(previous_data.get("style_words")),
        "color_preferences": string_list(next_data.get("color_preferences"))
        or string_list(previous_data.get("color_preferences")),
        "font_preference": string_value(next_data.get("font_preference"))
        or string_value(previous_data.get("font_preference")),
        "corner_style": string_value(next_data.get("corner_style"))
        or string_value(previous_data.get("corner_style"))
        or "soft",
        "seo_title": string_value(next_data.get("seo_title")) or string_value(previous_data.get("seo_title")),
        "seo_description": string_value(next_data.get("seo_description"))
        or string_value(previous_data.get("seo_description")),
        "missing_fields": string_list(next_data.get("missing_fields"))
        or string_list(previous_data.get("missing_fields")),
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
        logo_preference=string_value(merged_data.get("logo_preference")),
        style_words=string_list(merged_data.get("style_words")),
        color_preferences=string_list(merged_data.get("color_preferences")),
        font_preference=string_value(merged_data.get("font_preference")),
        corner_style=string_value(merged_data.get("corner_style")) or "soft",
        seo_title=string_value(merged_data.get("seo_title")),
        seo_description=string_value(merged_data.get("seo_description")),
        missing_fields=string_list(merged_data.get("missing_fields")),
    )
