from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteProfileContext, OrionSiteProfileSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_profile._utils import string_value
from app.services.orion.site_profile.cards.site_type.contract import (
    card_contract_for_model,
    empty_card_summary,
)
from app.services.orion.site_profile.page_context import site_profile_page_context_for_model


SITE_TYPE_SUMMARY_SYSTEM_PROMPT = (
    "You are an Orion card summary assistant for Step 01 Site Type. "
    "Your job is to extract only the fields allowed by the active card. "
    "Do not answer questions. Do not save data. Do not include starter pages, media organization, branding, visual style, SEO, header, or footer fields. "
    "Return JSON only. Keep JSON keys in English."
)

SITE_TYPE_SUMMARY_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "site_type",
        "business_type",
        "primary_work",
        "audience",
        "missing_fields",
    ],
    "properties": {
        "site_type": {"type": ["string", "null"]},
        "business_type": {"type": ["string", "null"]},
        "primary_work": {"type": ["string", "null"]},
        "audience": {"type": ["string", "null"]},
        "missing_fields": {"type": "array", "items": {"type": "string"}},
    },
}


def summarize_site_type_card(
    *,
    admin_message: str,
    current_card_draft: dict[str, object] | None = None,
    context: OrionSiteProfileContext | None = None,
) -> OrionSiteProfileSummary:
    card_contract = card_contract_for_model()
    model_input: dict[str, object] = {
        "task": "site_profile_site_type_summary",
        "step": "site_profile",
        "page_context": site_profile_page_context_for_model(),
        "active_card": card_contract,
        "current_card_draft": _compact_site_type_draft(current_card_draft),
        "output_shape": {
            "site_type": "string|null",
            "business_type": "string|null",
            "primary_work": "string|null",
            "audience": "string|null",
            "missing_fields": ["primary_work"],
        },
        "rules": {
            "card_boundary": [
                "Extract only site_type, business_type, primary_work, and audience.",
                "Do not extract starter pages, page templates, media roles, media collections, site name, logo, colors, fonts, theme, SEO, header, footer, or contact details.",
                "primary_work means what the person, business, organization, or project actually does, makes, offers, sells, or shows.",
                "site_type and business_type may be inferred from primary_work when the admin gives enough context.",
                "Preserve current_card_draft values unless the admin clearly changes or removes them.",
            ],
            "missing_fields": [
                "Only primary_work is required for this card.",
                "Do not mark audience missing; it is useful later but optional.",
            ],
        },
        "admin_message": admin_message,
    }

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_profile_site_type_summary",
        json_schema=SITE_TYPE_SUMMARY_SCHEMA,
        system_prompt=SITE_TYPE_SUMMARY_SYSTEM_PROMPT,
    )

    if model_result.status == "completed" and model_result.output is not None:
        output = model_result.output
        return _summary_from_site_type_output(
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

    return _summary_from_site_type_output(
        admin_message=admin_message,
        context=context,
        model_input=model_input,
        output=_compact_site_type_draft(current_card_draft),
        model_status=model_result.status,
    )


def _summary_from_site_type_output(
    *,
    admin_message: str,
    context: OrionSiteProfileContext | None,
    model_input: dict[str, object],
    output: dict[str, Any],
    model_status: str,
) -> OrionSiteProfileSummary:
    site_type = string_value(output.get("site_type"))
    business_type = string_value(output.get("business_type"))
    primary_work = string_value(output.get("primary_work"))
    audience = string_value(output.get("audience"))
    missing_fields = _missing_fields(output.get("missing_fields"), primary_work)

    return OrionSiteProfileSummary(
        admin_message=admin_message,
        context=context,
        model_status=model_status,
        model_input={
            **model_input,
            "card_key": "site_type",
            "card_summary": {
                "site_type": site_type or None,
                "business_type": business_type or None,
                "primary_work": primary_work or None,
                "audience": audience or None,
                "missing_fields": missing_fields,
            },
        },
        site_type=site_type,
        business_type=business_type,
        work=primary_work,
        audience=audience,
        missing_fields=missing_fields,
    )


def _compact_site_type_draft(value: dict[str, object] | None) -> dict[str, object | None]:
    draft = empty_card_summary()
    if not value:
        return draft

    draft["site_type"] = string_value(value.get("site_type")) or None
    draft["business_type"] = string_value(value.get("business_type")) or None
    draft["primary_work"] = string_value(value.get("primary_work")) or string_value(value.get("work")) or None
    draft["audience"] = string_value(value.get("audience")) or None
    return draft


def _missing_fields(value: Any, primary_work: str) -> list[str]:
    if isinstance(value, list):
        fields = [field for field in value if isinstance(field, str) and field in {"primary_work"}]
    else:
        fields = []

    if not primary_work and "primary_work" not in fields:
        fields.append("primary_work")

    return fields
