from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteProfileSummary
from app.services.orion.text import string_list, string_value


CARD_OWNED_FIELDS: dict[str, set[str]] = {
    "site_type": {
        "suggested_profile_key",
        "site_type",
        "business_type",
        "primary_work",
        "audience",
        "tone",
    },
    "starter_pages": {
        "suggested_templates",
        "suggested_default_pages",
    },
    "media": {
        "suggested_media_roles",
        "suggested_collections",
    },
}


def compact_site_profile_summary_context(value: Any) -> dict[str, object] | None:
    if not isinstance(value, dict):
        return None

    compact: dict[str, object] = {
        "site_type": {
            "suggested_profile_key": string_value(value.get("suggested_profile_key")),
            "site_type": string_value(value.get("site_type")),
            "business_type": string_value(value.get("business_type")),
            "primary_work": string_value(value.get("primary_work")) or string_value(value.get("work")),
            "audience": string_value(value.get("audience")),
        },
        "starter_pages": {
            "suggested_templates": string_list(value.get("suggested_templates")),
            "suggested_default_pages": string_list(value.get("suggested_default_pages")),
        },
        "media": {
            "suggested_media_roles": string_list(value.get("suggested_media_roles")),
            "suggested_collections": string_list(value.get("suggested_collections")),
        },
    }
    tone = string_list(value.get("tone"))
    if tone:
        site_type_data = compact.get("site_type")
        if isinstance(site_type_data, dict):
            site_type_data["tone"] = tone
    return compact


def summary_dict(value: OrionSiteProfileSummary | dict[str, object] | None) -> dict[str, object]:
    if value is None:
        return {}
    if isinstance(value, OrionSiteProfileSummary):
        dumped = value.model_dump()
        return dumped if isinstance(dumped, dict) else {}
    return value if isinstance(value, dict) else {}


def active_card_key(summary: OrionSiteProfileSummary | dict[str, object] | None) -> str | None:
    summary_data = summary_dict(summary)
    model_input = summary_data.get("model_input")
    if not isinstance(model_input, dict):
        return None

    card_key = string_value(model_input.get("card_key"))
    if card_key:
        return card_key

    card_summary = model_input.get("card_summary")
    if isinstance(card_summary, dict):
        return string_value(card_summary.get("card_key"))
    return None


def card_owns_field(card_key: str | None, field_name: str) -> bool:
    return field_name in CARD_OWNED_FIELDS.get(card_key or "", set())


def _merge_text_field(
    *,
    card_key: str | None,
    field_name: str,
    next_data: dict[str, object],
    previous_data: dict[str, object],
    aliases: tuple[str, ...] = (),
) -> str:
    lookup_keys = (field_name, *aliases)
    next_value = ""
    for key in lookup_keys:
        next_value = string_value(next_data.get(key))
        if next_value:
            break

    if card_owns_field(card_key, field_name):
        if next_value:
            return next_value
        for key in lookup_keys:
            previous_value = string_value(previous_data.get(key))
            if previous_value:
                return previous_value
        return ""

    if next_value:
        return next_value

    for key in lookup_keys:
        previous_value = string_value(previous_data.get(key))
        if previous_value:
            return previous_value
    return ""


def _merge_list_field(
    *,
    card_key: str | None,
    field_name: str,
    next_data: dict[str, object],
    previous_data: dict[str, object],
) -> list[str]:
    next_value = string_list(next_data.get(field_name))
    if card_owns_field(card_key, field_name):
        return next_value or string_list(previous_data.get(field_name))
    return next_value or string_list(previous_data.get(field_name))


def missing_fields_for(summary: OrionSiteProfileSummary) -> list[str]:
    missing: list[str] = []
    if not summary.primary_work:
        missing.append("primary_work")
    return missing


def merge_site_profile_summary(
    previous: OrionSiteProfileSummary | dict[str, object] | None,
    next_summary: OrionSiteProfileSummary,
) -> OrionSiteProfileSummary:
    previous_summary = summary_dict(previous)
    next_data = next_summary.model_dump()
    card_key = active_card_key(next_summary)

    merged = OrionSiteProfileSummary(
        admin_message=next_summary.admin_message,
        context=next_summary.context,
        model_status=next_summary.model_status,
        model_input=next_summary.model_input,
        suggested_profile_key=_merge_text_field(
            card_key=card_key,
            field_name="suggested_profile_key",
            next_data=next_data,
            previous_data=previous_summary,
        ),
        site_type=_merge_text_field(
            card_key=card_key,
            field_name="site_type",
            next_data=next_data,
            previous_data=previous_summary,
        ),
        business_type=_merge_text_field(
            card_key=card_key,
            field_name="business_type",
            next_data=next_data,
            previous_data=previous_summary,
        ),
        primary_work=_merge_text_field(
            card_key=card_key,
            field_name="primary_work",
            next_data=next_data,
            previous_data=previous_summary,
            aliases=("work",),
        ),
        audience=_merge_text_field(
            card_key=card_key,
            field_name="audience",
            next_data=next_data,
            previous_data=previous_summary,
        ),
        tone=_merge_list_field(
            card_key=card_key,
            field_name="tone",
            next_data=next_data,
            previous_data=previous_summary,
        ),
        suggested_templates=_merge_list_field(
            card_key=card_key,
            field_name="suggested_templates",
            next_data=next_data,
            previous_data=previous_summary,
        ),
        suggested_default_pages=_merge_list_field(
            card_key=card_key,
            field_name="suggested_default_pages",
            next_data=next_data,
            previous_data=previous_summary,
        ),
        suggested_media_roles=_merge_list_field(
            card_key=card_key,
            field_name="suggested_media_roles",
            next_data=next_data,
            previous_data=previous_summary,
        ),
        suggested_collections=_merge_list_field(
            card_key=card_key,
            field_name="suggested_collections",
            next_data=next_data,
            previous_data=previous_summary,
        ),
        deferred_to_site_config=string_list(next_data.get("deferred_to_site_config"))
        or string_list(previous_summary.get("deferred_to_site_config")),
        missing_fields=[],
    )
    merged.missing_fields = missing_fields_for(merged)
    return merged
