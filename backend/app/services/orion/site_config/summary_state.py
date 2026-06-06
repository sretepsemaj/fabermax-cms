from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteSummary
from app.services.orion.text import string_list, string_value


def compact_site_config_summary_context(value: Any) -> dict[str, object] | None:
    if not isinstance(value, dict):
        return None

    return {
        "site_name": string_value(value.get("site_name")),
        "short_description": string_value(value.get("short_description")),
        "logo_preference": string_value(value.get("logo_preference")),
        "style_words": string_list(value.get("style_words")),
        "color_preferences": string_list(value.get("color_preferences")),
        "font_preference": string_value(value.get("font_preference")),
        "corner_style": string_value(value.get("corner_style")),
        "seo_title": string_value(value.get("seo_title")),
        "seo_description": string_value(value.get("seo_description")),
        "missing_fields": string_list(value.get("missing_fields")),
    }


def current_site_config_summary_data(current_summary: OrionSiteSummary | None) -> dict[str, object]:
    if current_summary is None:
        return {}
    return compact_site_config_summary_context(current_summary.model_dump()) or {}
