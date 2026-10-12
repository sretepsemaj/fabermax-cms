
from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteContext, OrionSiteSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_config.cards.typography.contract import (
    card_contract_for_model,
    empty_card_summary,
)
from app.services.orion.site_config.page_context import (
    site_config_page_context_for_model,
)
from app.services.orion.text import string_value

TYPOGRAPHY_SUMMARY_SYSTEM_PROMPT = (
    "You are an Orion card summary assistant for Step 02 Typography. "
    "Your job is to extract only the fields allowed by the active card. "
    "Do not answer questions. Do not save data. Do not include unrelated Site Identity & Theme fields. "
    "Return JSON only. Keep JSON keys in English."
)

TYPOGRAPHY_SUMMARY_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "primary_font",
        "brand_font",
        "nav_font",
        "missing_fields",
    ],
    "properties": {
        "primary_font": {"type": ["string", "null"]},
        "brand_font": {"type": ["string", "null"]},
        "nav_font": {"type": ["string", "null"]},
        "missing_fields": {"type": "array", "items": {"type": "string"}},
    },
}


def summarize_typography_card(
    *,
    admin_message: str,
    current_card_draft: dict[str, object] | None = None,
    context: OrionSiteContext | None = None,
    topic: str | None = None,
    proposal_task: str | None = None,
) -> OrionSiteSummary:
    card_contract = card_contract_for_model()
    compact_draft = _compact_typography_draft(current_card_draft)
    model_input = _typography_model_input(
        admin_message=admin_message,
        current_card_draft=compact_draft,
        card_contract=card_contract,
        topic=topic,
        proposal_task=proposal_task,
    )

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_config_typography_summary",
        json_schema=TYPOGRAPHY_SUMMARY_SCHEMA,
        system_prompt=TYPOGRAPHY_SUMMARY_SYSTEM_PROMPT,
    )

    if model_result.status == "completed" and model_result.output is not None:
        output = model_result.output
        return _summary_from_typography_output(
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

    return _summary_from_typography_output(
        admin_message=admin_message,
        context=context,
        model_input=model_input,
        output=compact_draft,
        model_status=model_result.status,
    )


def _typography_model_input(
    *,
    admin_message: str,
    current_card_draft: dict[str, object | None],
    card_contract: dict[str, Any],
    topic: str | None,
    proposal_task: str | None,
) -> dict[str, object]:
    compact_input = {
        "task": proposal_task or "site_config_typography_summary",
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
            "primary_font": "string|null",
            "brand_font": "string|null",
            "nav_font": "string|null",
            "missing_fields": ["primary_font"],
        },
        "proposal_handoff": {
            "card_key": "typography",
            "focus_topic": topic,
            "required_fields": ["primary_font"],
        },
        "rules": {
            "card_boundary": [
                "Extract only primary_font, brand_font, and nav_font.",
                "Do not extract site name, logo, colors, SEO, buttons, theme, style words, or descriptions.",
                "If the admin gives a broad preference like clean, modern, readable, or professional, map it to a practical font direction.",
                "If the admin names a specific font, return that exact font name.",
                "If the admin says the brand font or nav font should inherit or stay normal, leave that field null.",
                "Preserve current_card_draft values unless the admin clearly changes or removes them.",
            ],
            "font_mapping": [
                "Use sans-serif for clean, modern, simple, sharp, professional, readable, or minimal font requests.",
                "Use serif for classic, editorial, formal, traditional, or literary font requests.",
                "Use script only if the admin explicitly asks for script, handwritten, cursive, or decorative.",
            ],
            "missing_fields": [
                "Only primary_font is required for this card.",
                "If the admin asks Orion to choose or suggests a broad style, return a primary_font and do not mark it missing.",
                "brand_font and nav_font are optional and should not be marked missing when left blank.",
            ],
        },
        "admin_message": admin_message,
        "topic": topic,
    }

    if proposal_task == "site_config_typography_summary":
        return compact_input

    return {
        **compact_input,
        "page_context": site_config_page_context_for_model(),
    }


def _summary_from_typography_output(
    *,
    admin_message: str,
    context: OrionSiteContext | None,
    model_input: dict[str, object],
    output: dict[str, Any],
    model_status: str,
) -> OrionSiteSummary:
    primary_font = string_value(output.get("primary_font"))
    brand_font = string_value(output.get("brand_font"))
    nav_font = string_value(output.get("nav_font"))
    missing_fields = _missing_fields(output.get("missing_fields"), primary_font)

    return OrionSiteSummary(
        admin_message=admin_message,
        context=context,
        model_status=model_status,
        model_input={
            **model_input,
            "card_key": "typography",
            "card_summary": {
                "primary_font": primary_font or None,
                "brand_font": brand_font or None,
                "nav_font": nav_font or None,
                "missing_fields": missing_fields,
            },
        },
        font_preference=primary_font,
        primary_font=primary_font,
        brand_font=brand_font,
        nav_font=nav_font,
        site_name_font=brand_font,
        missing_fields=missing_fields,
    )


def _compact_typography_draft(value: dict[str, object] | None) -> dict[str, object | None]:
    draft = empty_card_summary()
    if not value:
        return draft

    draft["primary_font"] = string_value(value.get("primary_font")) or None
    draft["brand_font"] = string_value(value.get("brand_font")) or None
    draft["nav_font"] = string_value(value.get("nav_font")) or None
    return draft


def _missing_fields(value: Any, primary_font: str) -> list[str]:
    if isinstance(value, list):
        fields = [field for field in value if isinstance(field, str) and field in {"primary_font"}]
    else:
        fields = []

    if not primary_font and "primary_font" not in fields:
        fields.append("primary_font")

    return fields
