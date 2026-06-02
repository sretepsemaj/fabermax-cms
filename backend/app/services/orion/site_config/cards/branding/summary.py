from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteCapabilities, OrionSiteSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_config.cards.branding.contract import (
    card_contract_for_model,
    empty_card_summary,
)
from app.services.orion.site_config.page_context import site_settings_page_context_for_model
from app.services.orion.site_profile._utils import string_value


BRANDING_SUMMARY_SYSTEM_PROMPT = (
    "You are an Orion card summary assistant for Step 02 Branding. "
    "Your job is to extract only the fields allowed by the active card. "
    "Do not answer questions. Do not save data. Do not include unrelated Site Settings fields. "
    "Return JSON only. Keep JSON keys in English."
)

BRANDING_SUMMARY_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "site_name",
        "logo_path",
        "site_name_font",
        "missing_fields",
    ],
    "properties": {
        "site_name": {"type": ["string", "null"]},
        "logo_path": {"type": ["string", "null"]},
        "site_name_font": {"type": ["string", "null"]},
        "missing_fields": {"type": "array", "items": {"type": "string"}},
    },
}


def summarize_branding_card(
    *,
    admin_message: str,
    current_card_draft: dict[str, object] | None = None,
    capabilities: OrionSiteCapabilities | None = None,
) -> OrionSiteSummary:
    card_contract = card_contract_for_model()
    model_input: dict[str, object] = {
        "task": "site_settings_branding_summary",
        "step": "site_settings",
        "page_context": site_settings_page_context_for_model(),
        "active_card": card_contract,
        "current_card_draft": _compact_branding_draft(current_card_draft),
        "output_shape": {
            "site_name": "string|null",
            "logo_path": "string|null",
            "site_name_font": "string|null",
            "missing_fields": ["site_name|logo_path|site_name_font"],
        },
        "rules": {
            "card_boundary": [
                "Extract only site_name, logo_path, and site_name_font.",
                "Do not extract colors, SEO, body font, typography, buttons, theme, style words, or descriptions.",
                "If the admin says they do not have a logo, set logo_path to null.",
                "If the admin says they do not want or do not have a special font, set site_name_font to null.",
                "Preserve current_card_draft values unless the admin clearly changes or removes them.",
            ],
            "missing_fields": [
                "Only site_name is required for this card.",
                "Do not mark logo_path or site_name_font missing when the admin leaves them blank or says they do not have one.",
            ],
        },
        "admin_message": admin_message,
    }

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_settings_branding_summary",
        json_schema=BRANDING_SUMMARY_SCHEMA,
        system_prompt=BRANDING_SUMMARY_SYSTEM_PROMPT,
    )

    if model_result.status == "completed" and model_result.output is not None:
        output = model_result.output
        return _summary_from_branding_output(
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

    return _summary_from_branding_output(
        admin_message=admin_message,
        capabilities=capabilities,
        model_input=model_input,
        output=_compact_branding_draft(current_card_draft),
        model_status=model_result.status,
    )


def _summary_from_branding_output(
    *,
    admin_message: str,
    capabilities: OrionSiteCapabilities | None,
    model_input: dict[str, object],
    output: dict[str, Any],
    model_status: str,
) -> OrionSiteSummary:
    site_name = string_value(output.get("site_name"))
    logo_path = string_value(output.get("logo_path"))
    site_name_font = string_value(output.get("site_name_font"))
    missing_fields = _missing_fields(output.get("missing_fields"), site_name)

    return OrionSiteSummary(
        admin_message=admin_message,
        capabilities=capabilities,
        model_status=model_status,
        model_input={
            **model_input,
            "card_key": "branding",
            "card_summary": {
                "site_name": site_name,
                "logo_path": logo_path or None,
                "site_name_font": site_name_font or None,
                "missing_fields": missing_fields,
            },
        },
        site_name=site_name,
        logo_preference="has_logo" if logo_path else "no_logo",
        font_preference=site_name_font,
        missing_fields=missing_fields,
    )


def _compact_branding_draft(value: dict[str, object] | None) -> dict[str, object | None]:
    draft = empty_card_summary()
    if not value:
        return draft

    draft["site_name"] = string_value(value.get("site_name")) or None
    draft["logo_path"] = string_value(value.get("logo_path")) or None
    draft["site_name_font"] = string_value(value.get("site_name_font")) or None
    return draft


def _missing_fields(value: Any, site_name: str) -> list[str]:
    if isinstance(value, list):
        fields = [field for field in value if isinstance(field, str) and field in {"site_name"}]
    else:
        fields = []

    if not site_name and "site_name" not in fields:
        fields.append("site_name")

    return fields
