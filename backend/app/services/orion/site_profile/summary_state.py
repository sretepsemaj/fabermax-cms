from __future__ import annotations

from typing import Any

from app.services.orion.text import string_list, string_value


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
        "suggested_media_roles": string_list(value.get("suggested_media_roles")),
        "suggested_collections": string_list(value.get("suggested_collections")),
    }
    tone = string_list(value.get("tone"))
    if tone:
        compact["tone"] = tone
    return compact
