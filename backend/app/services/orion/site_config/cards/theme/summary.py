from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteContext, OrionSiteSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_config.cards.theme.contract import (
    card_contract_for_model,
    empty_card_summary,
)
from app.services.orion.site_config.page_context import (
    site_config_page_context_for_model,
)
from app.services.orion.text import string_value

THEME_SUMMARY_SYSTEM_PROMPT = (
    "You are an Orion card summary assistant for Step 02 Theme. "
    "Your job is to extract only the fields allowed by the active card. "
    "Do not answer questions. Do not save data. Do not include unrelated Site Identity & Theme fields. "
    "Return JSON only. Keep JSON keys in English."
)

THEME_SUMMARY_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "primary_color",
        "accent_color",
        "theme_mode",
        "missing_fields",
    ],
    "properties": {
        "primary_color": {"type": ["string", "null"]},
        "accent_color": {"type": ["string", "null"]},
        "theme_mode": {"type": ["string", "null"], "enum": ["light", "dark", None]},
        "missing_fields": {"type": "array", "items": {"type": "string"}},
    },
}


def summarize_theme_card(
    *,
    admin_message: str,
    current_card_draft: dict[str, object] | None = None,
    context: OrionSiteContext | None = None,
    topic: str | None = None,
    proposal_task: str | None = None,
) -> OrionSiteSummary:
    card_contract = card_contract_for_model()
    compact_draft = _compact_theme_draft(current_card_draft)
    model_input = _theme_model_input(
        admin_message=admin_message,
        current_card_draft=compact_draft,
        card_contract=card_contract,
        topic=topic,
        proposal_task=proposal_task,
    )

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_config_theme_summary",
        json_schema=THEME_SUMMARY_SCHEMA,
        system_prompt=THEME_SUMMARY_SYSTEM_PROMPT,
    )

    if model_result.status == "completed" and model_result.output is not None:
        output = model_result.output
        return _summary_from_theme_output(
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

    return _summary_from_theme_output(
        admin_message=admin_message,
        context=context,
        model_input=model_input,
        output=compact_draft,
        model_status=model_result.status,
    )


def _theme_model_input(
    *,
    admin_message: str,
    current_card_draft: dict[str, object | None],
    card_contract: dict[str, Any],
    topic: str | None,
    proposal_task: str | None,
) -> dict[str, object]:
    compact_input = {
        "task": proposal_task or "site_config_theme_summary",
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
            "primary_color": "string|null",
            "accent_color": "string|null",
            "theme_mode": "light|dark|null",
            "missing_fields": ["primary_color", "theme_mode"],
        },
        "proposal_handoff": {
            "card_key": "theme",
            "focus_topic": topic,
            "required_fields": ["primary_color", "theme_mode"],
        },
        "rules": {
            "card_boundary": [
                "Extract only primary_color, accent_color, and theme_mode.",
                "Do not extract fonts, logo, site name, SEO, buttons, corner radius, layout, style words, or descriptions.",
                "Preserve current_card_draft values unless the admin clearly changes or removes them.",
            ],
            "theme_defaults": [
                "Use light unless the admin clearly asks for dark.",
                "If the admin gives one color, use it as primary_color and leave accent_color null.",
                "If the admin gives two colors, use the first as primary_color and the second as accent_color.",
                "Do not invent hex values. Return color names or exact color values the admin provided.",
            ],
            "missing_fields": [
                "primary_color is required for this card.",
                "theme_mode is required, but can be inferred as light unless the admin asks for dark.",
                "accent_color is optional and should not be marked missing.",
            ],
        },
        "admin_message": admin_message,
        "topic": topic,
    }

    if proposal_task == "site_config_theme_summary":
        return compact_input

    return {
        **compact_input,
        "page_context": site_config_page_context_for_model(),
    }


def _summary_from_theme_output(
    *,
    admin_message: str,
    context: OrionSiteContext | None,
    model_input: dict[str, object],
    output: dict[str, Any],
    model_status: str,
) -> OrionSiteSummary:
    primary_color = string_value(output.get("primary_color"))
    accent_color = string_value(output.get("accent_color"))
    theme_mode = _theme_mode(output.get("theme_mode"))
    missing_fields = _missing_fields(output.get("missing_fields"), primary_color, theme_mode)
    color_preferences = [color for color in [primary_color, accent_color] if color]

    return OrionSiteSummary(
        admin_message=admin_message,
        context=context,
        model_status=model_status,
        model_input={
            **model_input,
            "card_key": "theme",
            "card_summary": {
                "primary_color": primary_color or None,
                "accent_color": accent_color or None,
                "theme_mode": theme_mode or None,
                "missing_fields": missing_fields,
            },
        },
        color_preferences=color_preferences,
        primary_color=primary_color,
        accent_color=accent_color,
        theme_mode=theme_mode,
        missing_fields=missing_fields,
    )


def _compact_theme_draft(value: dict[str, object] | None) -> dict[str, object | None]:
    draft = empty_card_summary()
    if not value:
        return draft

    draft["primary_color"] = string_value(value.get("primary_color")) or None
    draft["accent_color"] = string_value(value.get("accent_color")) or None
    draft["theme_mode"] = _theme_mode(value.get("theme_mode"))
    return draft


def _theme_mode(value: Any) -> str:
    mode = string_value(value).lower()
    return mode if mode in {"light", "dark"} else ""


def _missing_fields(value: Any, primary_color: str, theme_mode: str) -> list[str]:
    allowed = {"primary_color", "theme_mode"}
    if isinstance(value, list):
        fields = [field for field in value if isinstance(field, str) and field in allowed]
    else:
        fields = []

    if not primary_color and "primary_color" not in fields:
        fields.append("primary_color")
    if not theme_mode and "theme_mode" not in fields:
        fields.append("theme_mode")

    return fields
