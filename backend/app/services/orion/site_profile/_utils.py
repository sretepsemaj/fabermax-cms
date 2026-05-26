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
