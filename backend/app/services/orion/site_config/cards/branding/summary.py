from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteContext, OrionSiteSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_config.cards.branding.contract import (
    card_contract_for_model,
    empty_card_summary,
)
from app.services.orion.site_config.page_context import (
    site_config_page_context_for_model,
)
from app.services.orion.text import string_value

BRANDING_SUMMARY_SYSTEM_PROMPT = (
    "You are an Orion card summary assistant for Step 02 Branding. "
    "Your job is to extract only the fields allowed by the active card. "
    "Do not answer questions. Do not save data. Do not include unrelated Site Identity & Theme fields. "
    "Return JSON only. Keep JSON keys in English."
)

BRANDING_SUMMARY_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "site_name",
        "logo_path",
        "logo_alt_text",
        "missing_fields",
    ],
    "properties": {
        "site_name": {"type": ["string", "null"]},
        "logo_path": {"type": ["string", "null"]},
        "logo_alt_text": {"type": ["string", "null"]},
        "missing_fields": {"type": "array", "items": {"type": "string"}},
    },
}



def summarize_branding_card(
    *,
    admin_message: str,
    current_card_draft: dict[str, object] | None = None,
    context: OrionSiteContext | None = None,
    topic: str | None = None,
    proposal_task: str | None = None,
) -> OrionSiteSummary:
    card_contract = card_contract_for_model()
    compact_draft = _compact_branding_draft(current_card_draft)
    model_input = _branding_model_input(
        admin_message=admin_message,
        current_card_draft=compact_draft,
        card_contract=card_contract,
        topic=topic,
        proposal_task=proposal_task,
    )

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_config_branding_summary",
        json_schema=BRANDING_SUMMARY_SCHEMA,
        system_prompt=BRANDING_SUMMARY_SYSTEM_PROMPT,
    )

    if model_result.status == "completed" and model_result.output is not None:
        output = model_result.output
        return _summary_from_branding_output(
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

    return _summary_from_branding_output(
        admin_message=admin_message,
        context=context,
        model_input=model_input,
        output=compact_draft,
        model_status=model_result.status,
    )



def _branding_model_input(
    *,
    admin_message: str,
    current_card_draft: dict[str, object | None],
    card_contract: dict[str, Any],
    topic: str | None,
    proposal_task: str | None,
) -> dict[str, object]:
    compact_input = {
        "task": proposal_task or "site_config_branding_summary",
        "step": "site_config",
        "active_card": {
            "card_key": card_contract.get("card_key"),
            "title": card_contract.get("title"),
            "purpose": card_contract.get("purpose"),
            "allowed_fields": card_contract.get("allowed_fields", []),
            "field_help": card_contract.get("field_help", {}),
            "required_fields": card_contract.get("required_fields", []),
            "rules": card_contract.get("rules", []),
            "allowed_modes": card_contract.get("allowed_modes", []),
        },
        "current_card_draft": current_card_draft,
        "output_shape": {
            "site_name": "string|null",
            "logo_path": "string|null",
            "logo_alt_text": "string|null",
            "missing_fields": ["site_name|logo_path|logo_alt_text"],
        },
        "proposal_handoff": {
            "card_key": "branding",
            "focus_topic": topic,
            "required_fields": ["site_name"],
        },
        "rules": {
            "card_boundary": [
                "Extract only site_name, logo_path, and logo_alt_text.",
                "Do not extract fonts, colors, SEO, body font, typography, buttons, theme, style words, or descriptions.",
                "If the admin says they do not have a logo, set logo_path to null.",
                "If the admin gives no logo alt text, leave logo_alt_text null.",
                "Preserve current_card_draft values unless the admin clearly changes or removes them.",
            ],
            "missing_fields": [
                "Only site_name is required for this card.",
                "Do not mark logo_path or logo_alt_text missing when the admin leaves them blank or says they do not have one.",
            ],
        },
        "admin_message": admin_message,
        "topic": topic,
    }

    if proposal_task == "site_config_branding_summary":
        return compact_input

    return {
        **compact_input,
        "page_context": site_config_page_context_for_model(),
    }



def _summary_from_branding_output(
    *,
    admin_message: str,
    context: OrionSiteContext | None,
    model_input: dict[str, object],
    output: dict[str, Any],
    model_status: str,
) -> OrionSiteSummary:
    site_name = string_value(output.get("site_name"))
    logo_path = string_value(output.get("logo_path"))
    logo_alt_text = string_value(output.get("logo_alt_text"))
    missing_fields = _missing_fields(output.get("missing_fields"), site_name)

    return OrionSiteSummary(
        admin_message=admin_message,
        context=context,
        model_status=model_status,
        model_input={
            **model_input,
            "card_key": "branding",
            "card_summary": {
                "site_name": site_name,
                "logo_path": logo_path or None,
                "logo_alt_text": logo_alt_text or None,
                "missing_fields": missing_fields,
            },
        },
        site_name=site_name,
        logo_preference="has_logo" if logo_path else "no_logo",
        logo_path=logo_path,
        logo_alt_text=logo_alt_text,
        missing_fields=missing_fields,
    )



def _compact_branding_draft(value: dict[str, object] | None) -> dict[str, object | None]:
    draft = empty_card_summary()
    if not value:
        return draft

    draft["site_name"] = string_value(value.get("site_name")) or None
    draft["logo_path"] = string_value(value.get("logo_path")) or None
    draft["logo_alt_text"] = string_value(value.get("logo_alt_text")) or None
    return draft



def _missing_fields(value: Any, site_name: str) -> list[str]:
    if isinstance(value, list):
        fields = [field for field in value if isinstance(field, str) and field in {"site_name"}]
    else:
        fields = []

    if not site_name and "site_name" not in fields:
        fields.append("site_name")

    return fields
