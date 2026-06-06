from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteProfileContext, OrionSiteProfileSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_profile._utils import string_list
from app.services.orion.site_profile.cards.media.contract import (
    card_contract_for_model,
    empty_card_summary,
)
from app.services.orion.site_profile.page_context import site_profile_page_context_for_model
from app.services.site_profile._vocabulary import sanitize_media_roles


MEDIA_SUMMARY_SYSTEM_PROMPT = (
    "You are an Orion card summary assistant for Step 01 Media. "
    "Your job is to extract only the fields allowed by the active card. "
    "Do not answer questions. Do not save data. Do not include site type, business type, starter pages, templates, branding, visual style, SEO, header, or footer fields. "
    "Return JSON only. Keep JSON keys, media role values, and collection values in English."
)

MEDIA_SUMMARY_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "suggested_media_roles",
        "suggested_collections",
        "missing_fields",
    ],
    "properties": {
        "suggested_media_roles": {
            "type": "array",
            "items": {"type": "string"},
        },
        "suggested_collections": {
            "type": "array",
            "items": {"type": "string"},
        },
        "missing_fields": {"type": "array", "items": {"type": "string"}},
    },
}

ALLOWED_MISSING_FIELDS = {"suggested_media_roles", "suggested_collections"}


def summarize_media_card(
    *,
    admin_message: str,
    current_card_draft: dict[str, object] | None = None,
    context: OrionSiteProfileContext | None = None,
) -> OrionSiteProfileSummary:
    card_contract = card_contract_for_model()
    allowed_media_roles = card_contract.get("allowed_media_roles", [])
    model_input: dict[str, object] = {
        "task": "site_profile_media_summary",
        "step": "site_profile",
        "page_context": site_profile_page_context_for_model(),
        "active_card": card_contract,
        "current_card_draft": _compact_media_draft(current_card_draft),
        "output_shape": {
            "suggested_media_roles": allowed_media_roles,
            "suggested_collections": ["string"],
            "missing_fields": ["suggested_media_roles|suggested_collections"],
        },
        "rules": {
            "card_boundary": [
                "Extract only suggested_media_roles and suggested_collections.",
                "Do not extract site type, business type, primary work, audience, starter pages, page templates, site name, logo, colors, fonts, theme, SEO, header, footer, or contact details.",
                "Use only allowed media role values for suggested_media_roles.",
                "suggested_collections should be concrete business-specific groups, not page names, route names, or system labels.",
                "Preserve current_card_draft values unless the admin clearly changes or removes them.",
            ],
            "media_rules": [
                "Media roles describe usage slots like hero_image, profile_image, inventory_image, service_image, contact_image, and project_image.",
                "Collections describe what the media or reusable content belongs to, such as product types, service types, project types, materials, menu groups, or categories of work.",
                "If the admin lists products, services, materials, project types, menu groups, or work categories, those usually belong in suggested_collections.",
                "Do not invent media role names outside the allowed list.",
            ],
            "missing_fields": [
                "This card can be skipped if the admin has no media organization preferences yet.",
                "Only mark a field missing when the admin clearly wants media roles or collections configured but does not provide enough detail and does not ask Orion to choose.",
            ],
        },
        "admin_message": admin_message,
    }

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_profile_media_summary",
        json_schema=MEDIA_SUMMARY_SCHEMA,
        system_prompt=MEDIA_SUMMARY_SYSTEM_PROMPT,
    )

    if model_result.status == "completed" and model_result.output is not None:
        output = model_result.output
        return _summary_from_media_output(
            admin_message=admin_message,
            context=context,
            model_input={
                **model_input,
                "model": {
                    "provider": model_result.provider,
                    "name": model_result.model,
                    "usage": model_result.usage,
                },
            },
            output=output,
            model_status=model_result.status,
        )

    return _summary_from_media_output(
        admin_message=admin_message,
        context=context,
        model_input=model_input,
        output=_compact_media_draft(current_card_draft),
        model_status=model_result.status,
    )


def _summary_from_media_output(
    *,
    admin_message: str,
    context: OrionSiteProfileContext | None,
    model_input: dict[str, object],
    output: dict[str, Any],
    model_status: str,
) -> OrionSiteProfileSummary:
    suggested_media_roles = _media_roles(output.get("suggested_media_roles"))
    suggested_collections = _collections(output.get("suggested_collections"))
    missing_fields = _missing_fields(output.get("missing_fields"))

    return OrionSiteProfileSummary(
        admin_message=admin_message,
        context=context,
        model_status=model_status,
        model_input={
            **model_input,
            "card_key": "media",
            "card_summary": {
                "suggested_media_roles": suggested_media_roles,
                "suggested_collections": suggested_collections,
                "missing_fields": missing_fields,
            },
        },
        suggested_media_roles=suggested_media_roles,
        suggested_collections=suggested_collections,
        missing_fields=missing_fields,
    )


def _compact_media_draft(value: dict[str, object] | None) -> dict[str, object]:
    draft = empty_card_summary()
    if not value:
        return draft

    draft["suggested_media_roles"] = _media_roles(value.get("suggested_media_roles"))
    draft["suggested_collections"] = _collections(value.get("suggested_collections"))
    return draft


def _media_roles(value: Any) -> list[str]:
    roles, _warnings = sanitize_media_roles(string_list(value))
    return roles


def _collections(value: Any) -> list[str]:
    collections: list[str] = []
    for item in string_list(value):
        compact = "_".join(str(item).strip().lower().replace("-", " ").split())
        if not compact:
            continue
        if compact not in collections:
            collections.append(compact)
    return collections


def _missing_fields(value: Any) -> list[str]:
    fields: list[str] = []
    for item in string_list(value):
        compact = item.strip()
        if compact in ALLOWED_MISSING_FIELDS and compact not in fields:
            fields.append(compact)
    return fields
