from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteProfileContext, OrionSiteProfileSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_profile.cards.site_type.contract import (
    card_contract_for_model,
    empty_card_summary,
)
from app.services.orion.site_profile.page_context import (
    site_profile_page_context_for_model,
)
from app.services.orion.text import string_value
from app.services.site_profile._site_profile_types import (
    SITE_PROFILE_TYPE_DEFINITIONS,
    infer_site_profile_type_key,
    site_profile_type_page_titles,
    site_profile_type_templates,
)

SITE_TYPE_SUMMARY_SYSTEM_PROMPT = (
    "You are an Orion card summary assistant for Step 01 Site Profile Type. "
    "Your job is to extract only the fields allowed by the active card. "
    "Do not answer questions. Do not save data. Do not include media organization, branding, visual style, SEO, header, or footer fields. "
    "Keep primary_work focused on what the business does, makes, offers, sells, or shows. "
    "Do not mix audience phrases like customers, clients, visitors, couples, homeowners, or students into primary_work. "
    "If the admin mentions who the site is for, put that in audience instead. "
    "Choose the best normalized site_profile_type_key for the business description when possible. "
    "Starter pages and starter templates should follow from that setup; do not ask the model to invent a separate page-planning step. "
    "Return JSON only. Keep JSON keys in English."
)

SITE_TYPE_SUMMARY_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "site_type",
        "site_profile_type_key",
        "business_type",
        "primary_work",
        "audience",
        "missing_fields",
    ],
    "properties": {
        "site_type": {"type": ["string", "null"]},
        "site_profile_type_key": {"type": ["string", "null"]},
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
    topic: str | None = None,
    proposal_task: str | None = None,
) -> OrionSiteProfileSummary:
    model_input = _site_type_model_input(
        admin_message=admin_message,
        current_card_draft=current_card_draft,
        topic=topic,
        proposal_task=proposal_task,
    )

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


def _site_type_model_input(
    *,
    admin_message: str,
    current_card_draft: dict[str, object] | None,
    topic: str | None,
    proposal_task: str | None,
) -> dict[str, object]:
    compact_draft = _compact_site_type_draft(current_card_draft)
    card_contract = _proposal_card_contract()
    base_input: dict[str, object] = {
        "task": proposal_task or "site_profile_site_type_summary",
        "step": "site_profile",
        "active_card": card_contract,
        "current_card_draft": compact_draft,
        "output_shape": {
            "site_type": "string|null",
            "site_profile_type_key": "string|null",
            "business_type": "string|null",
            "primary_work": "string|null",
            "audience": "string|null",
            "suggested_default_pages": ["string"],
            "suggested_templates": ["home|content|media|contact"],
            "missing_fields": ["primary_work"],
        },
        "site_profile_type_options": [
            {"key": definition["key"], "label": definition["label"]}
            for definition in SITE_PROFILE_TYPE_DEFINITIONS
        ],
        "rules": {
            "card_boundary": [
                "Extract only site_type, site_profile_type_key, business_type, primary_work, and audience.",
                "Starter pages and starter templates are derived from the chosen setup and should stay consistent with that setup.",
                "Do not extract media roles, media collections, site name, logo, colors, fonts, theme, SEO, header, footer, or contact details.",
                "primary_work means what the person, business, organization, or project actually does, makes, offers, sells, or shows.",
                "Keep primary_work clean and generic. Do not include audience phrases like for customers, for clients, for visitors, or for homeowners in primary_work.",
                "site_type and business_type may be inferred from primary_work when the admin gives enough context.",
                "Choose site_profile_type_key from the provided normalized site profile type keys when the business description is specific enough.",
                "If the admin mentions who the site is for, infer audience separately when possible.",
                "Preserve current_card_draft values unless the admin clearly changes or removes them.",
            ],
            "missing_fields": [
                "Only primary_work is required for this card.",
                "Do not mark audience missing; it is useful later but optional.",
            ],
        },
        "admin_message": admin_message,
    }
    if topic:
        base_input["topic"] = topic

    if proposal_task == "site_profile_site_type_summary":
        base_input["proposal_handoff"] = {
            "card_key": "site_type",
            "required_fields": ["primary_work"],
            "focus_topic": topic,
        }
        return base_input

    return {
        **base_input,
        "page_context": site_profile_page_context_for_model(),
    }


def _proposal_card_contract() -> dict[str, object]:
    card_contract = card_contract_for_model()
    return {
        key: value
        for key, value in card_contract.items()
        if key != "out_of_scope"
    }


def _summary_from_site_type_output(
    *,
    admin_message: str,
    context: OrionSiteProfileContext | None,
    model_input: dict[str, object],
    output: dict[str, Any],
    model_status: str,
) -> OrionSiteProfileSummary:
    site_type = string_value(output.get("site_type"))
    site_profile_type_key = string_value(output.get("site_profile_type_key"))
    business_type = string_value(output.get("business_type"))
    primary_work = string_value(output.get("primary_work"))
    audience = string_value(output.get("audience"))
    primary_work, audience = _normalize_site_type_fields(
        admin_message=admin_message,
        primary_work=primary_work,
        audience=audience,
    )
    site_profile_type_key = _resolved_site_profile_type_key(
        site_profile_type_key=site_profile_type_key,
        admin_message=admin_message,
        site_type=site_type,
        business_type=business_type,
        primary_work=primary_work,
    )
    missing_fields = _missing_fields(output.get("missing_fields"), primary_work)
    suggested_default_pages = site_profile_type_page_titles(site_profile_type_key)
    suggested_templates = site_profile_type_templates(site_profile_type_key)

    return OrionSiteProfileSummary(
        admin_message=admin_message,
        context=context,
        model_status=model_status,
        model_input={
            **model_input,
            "card_key": "site_type",
            "card_summary": {
                "site_type": site_type or None,
                "site_profile_type_key": site_profile_type_key or None,
                "business_type": business_type or None,
                "primary_work": primary_work or None,
                "audience": audience or None,
                "suggested_default_pages": suggested_default_pages,
                "suggested_templates": suggested_templates,
                "missing_fields": missing_fields,
            },
        },
        site_type=site_type,
        site_profile_type_key=site_profile_type_key,
        business_type=business_type,
        primary_work=primary_work,
        audience=audience,
        suggested_default_pages=suggested_default_pages,
        suggested_templates=suggested_templates,
        missing_fields=missing_fields,
    )


def _compact_site_type_draft(value: dict[str, object] | None) -> dict[str, object | None]:
    draft = empty_card_summary()
    if not value:
        return draft

    draft["site_type"] = string_value(value.get("site_type")) or None
    draft["site_profile_type_key"] = string_value(value.get("site_profile_type_key")) or string_value(value.get("starter_category_key")) or None
    draft["business_type"] = string_value(value.get("business_type")) or None
    draft["primary_work"] = string_value(value.get("primary_work")) or string_value(value.get("work")) or None
    draft["audience"] = string_value(value.get("audience")) or None
    draft["suggested_default_pages"] = value.get("suggested_default_pages") if isinstance(value.get("suggested_default_pages"), list) else []
    draft["suggested_templates"] = value.get("suggested_templates") if isinstance(value.get("suggested_templates"), list) else []
    return draft


AUDIENCE_HINT_WORDS = {
    "customer",
    "customers",
    "client",
    "clients",
    "visitor",
    "visitors",
    "homeowner",
    "homeowners",
    "student",
    "students",
    "member",
    "members",
    "buyer",
    "buyers",
    "shopper",
    "shoppers",
    "collector",
    "collectors",
}


def _normalize_site_type_fields(
    *,
    admin_message: str,
    primary_work: str,
    audience: str,
) -> tuple[str, str]:
    cleaned_primary_work = primary_work.strip()
    cleaned_audience = audience.strip()

    if not cleaned_primary_work:
        return cleaned_primary_work, cleaned_audience

    lower_primary_work = cleaned_primary_work.lower()
    split_token = " for "
    if split_token not in lower_primary_work:
        return cleaned_primary_work, cleaned_audience

    work_part, audience_part = cleaned_primary_work.rsplit(split_token, 1)
    audience_candidate = audience_part.strip()
    if not audience_candidate:
        return cleaned_primary_work, cleaned_audience

    audience_words = {word.strip(" ,.!?;:").lower() for word in audience_candidate.split()}
    if not audience_words.intersection(AUDIENCE_HINT_WORDS):
        return cleaned_primary_work, cleaned_audience

    inferred_audience = cleaned_audience or audience_candidate
    return work_part.strip(), inferred_audience


def _resolved_site_profile_type_key(
    *,
    site_profile_type_key: str,
    admin_message: str,
    site_type: str,
    business_type: str,
    primary_work: str,
) -> str:
    explicit = string_value(site_profile_type_key)
    if explicit and any(definition["key"] == explicit for definition in SITE_PROFILE_TYPE_DEFINITIONS):
        return explicit
    return infer_site_profile_type_key(admin_message, site_type, business_type, primary_work)


def _missing_fields(value: Any, primary_work: str) -> list[str]:
    if not primary_work.strip():
        return ["primary_work"]

    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip() == "primary_work"]
    return []
