
from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteCapabilities, OrionSiteSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_config.cards.typography.contract import (
    card_contract_for_model,
    empty_card_summary,
)
from app.services.orion.site_config.page_context import site_settings_page_context_for_model
from app.services.orion.site_profile._utils import string_value


TYPOGRAPHY_SUMMARY_SYSTEM_PROMPT = (
    "You are an Orion card summary assistant for Step 02 Typography. "
    "Your job is to extract only the fields allowed by the active card. "
    "Do not answer questions. Do not save data. Do not include unrelated Site Settings fields. "
    "Return JSON only. Keep JSON keys in English."
)

TYPOGRAPHY_SUMMARY_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "primary_font",
        "missing_fields",
    ],
    "properties": {
        "primary_font": {"type": ["string", "null"]},
        "missing_fields": {"type": "array", "items": {"type": "string"}},
    },
}


def summarize_typography_card(
    *,
    admin_message: str,
    current_card_draft: dict[str, object] | None = None,
    capabilities: OrionSiteCapabilities | None = None,
) -> OrionSiteSummary:
    card_contract = card_contract_for_model()
    model_input: dict[str, object] = {
        "task": "site_settings_typography_summary",
        "step": "site_settings",
        "page_context": site_settings_page_context_for_model(),
        "active_card": card_contract,
        "current_card_draft": _compact_typography_draft(current_card_draft),
        "output_shape": {
            "primary_font": "string|null",
            "missing_fields": ["primary_font"],
        },
        "rules": {
            "card_boundary": [
                "Extract only primary_font.",
                "Do not extract site name, logo, site name font, colors, SEO, buttons, theme, style words, or descriptions.",
                "If the admin gives a broad preference like clean, modern, readable, or professional, map it to a practical font direction.",
                "If the admin names a specific font, return that exact font name.",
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
            ],
        },
        "admin_message": admin_message,
    }

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_settings_typography_summary",
        json_schema=TYPOGRAPHY_SUMMARY_SCHEMA,
        system_prompt=TYPOGRAPHY_SUMMARY_SYSTEM_PROMPT,
    )

    if model_result.status == "completed" and model_result.output is not None:
        output = model_result.output
        return _summary_from_typography_output(
            admin_message=admin_message,
            capabilities=capabilities,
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
        capabilities=capabilities,
        model_input=model_input,
        output=_compact_typography_draft(current_card_draft),
        model_status=model_result.status,
    )


def _summary_from_typography_output(
    *,
    admin_message: str,
    capabilities: OrionSiteCapabilities | None,
    model_input: dict[str, object],
    output: dict[str, Any],
    model_status: str,
) -> OrionSiteSummary:
    primary_font = string_value(output.get("primary_font"))
    missing_fields = _missing_fields(output.get("missing_fields"), primary_font)

    return OrionSiteSummary(
        admin_message=admin_message,
        capabilities=capabilities,
        model_status=model_status,
        model_input={
            **model_input,
            "card_key": "typography",
            "card_summary": {
                "primary_font": primary_font or None,
                "missing_fields": missing_fields,
            },
        },
        font_preference=primary_font,
        missing_fields=missing_fields,
    )


def _compact_typography_draft(value: dict[str, object] | None) -> dict[str, object | None]:
    draft = empty_card_summary()
    if not value:
        return draft

    draft["primary_font"] = string_value(value.get("primary_font")) or None
    return draft


def _missing_fields(value: Any, primary_font: str) -> list[str]:
    if isinstance(value, list):
        fields = [field for field in value if isinstance(field, str) and field in {"primary_font"}]
    else:
        fields = []

    if not primary_font and "primary_font" not in fields:
        fields.append("primary_font")

    return fields
