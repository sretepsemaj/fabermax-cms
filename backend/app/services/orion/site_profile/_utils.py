from __future__ import annotations

from typing import Any


DEFERRED_SITE_PROFILE_MISSING_FIELDS = {
    "address",
    "brand_assets",
    "business_name",
    "colors",
    "contact_details",
    "email",
    "feeling",
    "first_impression",
    "fonts",
    "hours",
    "license_info",
    "logo",
    "phone",
    "seo",
    "site_feeling",
    "site_name",
    "street_address",
    "tone",
}


def string_value(value: Any) -> str:
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, list):
        return ", ".join(str(item).strip() for item in value if str(item).strip())
    return ""


def string_list(value: Any) -> list[str]:
    if isinstance(value, str):
        compact = value.strip()
        return [compact] if compact else []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    return []


def missing_field_key(value: str) -> str:
    return value.strip().lower().replace("-", "_").replace(" ", "_")


def sanitize_missing_fields(values: Any) -> list[str]:
    return [
        field
        for field in string_list(values)
        if missing_field_key(field) not in DEFERRED_SITE_PROFILE_MISSING_FIELDS
    ]


def compact_site_profile_summary_context(value: Any) -> dict[str, object] | None:
    if not isinstance(value, dict):
        return None

    compact: dict[str, object] = {
        "suggested_profile_key": string_value(value.get("suggested_profile_key")),
        "site_type": string_value(value.get("site_type")),
        "business_type": string_value(value.get("business_type")),
        "work": string_value(value.get("work")),
        "audience": string_value(value.get("audience")),
        "suggested_templates": string_list(value.get("suggested_templates")),
        "suggested_default_pages": string_list(value.get("suggested_default_pages")),
        "suggested_asset_roles": string_list(value.get("suggested_asset_roles")),
        "suggested_collections": string_list(value.get("suggested_collections")),
    }
    tone = string_list(value.get("tone"))
    if tone:
        compact["tone"] = tone
    return compact


def compact_site_settings_summary_context(value: Any) -> dict[str, object] | None:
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
