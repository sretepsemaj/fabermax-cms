from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteContext, OrionSiteSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_config.cards.components.contract import (
    card_contract_for_model,
    empty_card_summary,
)
from app.services.orion.site_config.page_context import (
    site_config_page_context_for_model,
)
from app.services.orion.text import string_value

COMPONENTS_SUMMARY_SYSTEM_PROMPT = (
    "You are an Orion card summary assistant for Step 02 Components. "
    "Your job is to extract only the fields allowed by the active card. "
    "Do not answer questions. Do not save data. Do not include unrelated Site Identity & Theme fields. "
    "Return JSON only. Keep JSON keys in English."
)

COMPONENTS_SUMMARY_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "container_width",
        "content_width",
        "card_radius",
        "button_radius",
        "input_radius",
        "missing_fields",
    ],
    "properties": {
        "container_width": {"type": ["string", "null"]},
        "content_width": {"type": ["string", "null"]},
        "card_radius": {"type": ["string", "null"]},
        "button_radius": {"type": ["string", "null"]},
        "input_radius": {"type": ["string", "null"]},
        "missing_fields": {"type": "array", "items": {"type": "string"}},
    },
}


def summarize_components_card(
    *,
    admin_message: str,
    current_card_draft: dict[str, object] | None = None,
    context: OrionSiteContext | None = None,
    topic: str | None = None,
    proposal_task: str | None = None,
) -> OrionSiteSummary:
    card_contract = card_contract_for_model()
    compact_draft = _compact_components_draft(current_card_draft)
    model_input = _components_model_input(
        admin_message=admin_message,
        current_card_draft=compact_draft,
        card_contract=card_contract,
        topic=topic,
        proposal_task=proposal_task,
    )

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_config_components_summary",
        json_schema=COMPONENTS_SUMMARY_SCHEMA,
        system_prompt=COMPONENTS_SUMMARY_SYSTEM_PROMPT,
    )

    if model_result.status == "completed" and model_result.output is not None:
        return _summary_from_components_output(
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
            output=model_result.output,
            model_status=model_result.status,
        )

    return _summary_from_components_output(
        admin_message=admin_message,
        context=context,
        model_input=model_input,
        output=compact_draft,
        model_status=model_result.status,
    )


def _components_model_input(
    *,
    admin_message: str,
    current_card_draft: dict[str, object | None],
    card_contract: dict[str, Any],
    topic: str | None,
    proposal_task: str | None,
) -> dict[str, object]:
    compact_input = {
        "task": proposal_task or "site_config_components_summary",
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
            "container_width": "string|null",
            "content_width": "string|null",
            "card_radius": "string|null",
            "button_radius": "string|null",
            "input_radius": "string|null",
            "missing_fields": [
                "container_width|content_width|card_radius|button_radius|input_radius",
            ],
        },
        "proposal_handoff": {
            "card_key": "components",
            "focus_topic": topic,
            "required_fields": [],
        },
        "rules": {
            "card_boundary": [
                "Extract only container_width, content_width, card_radius, button_radius, and input_radius.",
                "Do not extract colors, fonts, logo, site name, SEO, starter pages, or contact details.",
                "Preserve current_card_draft values unless the admin clearly changes or removes them.",
            ],
            "radius_mapping": [
                "For sharp or square corners, use 0px.",
                "For soft, subtle, or slightly rounded corners, use 8px for cards, 6px for buttons, and 6px for inputs.",
                "For rounded or friendly corners, use 16px for cards, 12px for buttons, and 12px for inputs.",
                "For pill buttons, use 999px for button_radius only.",
                "If the admin gives an exact px, rem, or CSS value, return that exact value for the relevant field.",
            ],
            "layout_defaults": [
                "Do not invent exact widths unless the admin asks Orion to choose.",
                "If the admin asks for a normal balanced layout, use 1120px for container_width and 720px for content_width.",
                "If the admin asks for a narrow reading layout, use 960px for container_width and 680px for content_width.",
                "If the admin asks for a wide layout, use 1280px for container_width and 780px for content_width.",
            ],
            "missing_fields": [
                "This card can be safely skipped if the admin has no component preferences.",
                "Only mark a field missing when the admin clearly wants to configure components but does not provide enough detail and did not ask Orion to choose.",
            ],
        },
        "admin_message": admin_message,
        "topic": topic,
    }

    if proposal_task == "site_config_components_summary":
        return compact_input

    return {
        **compact_input,
        "page_context": site_config_page_context_for_model(),
    }


def _summary_from_components_output(
    *,
    admin_message: str,
    context: OrionSiteContext | None,
    model_input: dict[str, object],
    output: dict[str, Any],
    model_status: str,
) -> OrionSiteSummary:
    container_width = _css_size(output.get("container_width"))
    content_width = _css_size(output.get("content_width"))
    card_radius = _css_size(output.get("card_radius"))
    button_radius = _css_size(output.get("button_radius"))
    input_radius = _css_size(output.get("input_radius"))
    missing_fields = _missing_fields(output.get("missing_fields"))

    return OrionSiteSummary(
        admin_message=admin_message,
        context=context,
        model_status=model_status,
        model_input={
            **model_input,
            "card_key": "components",
            "card_summary": {
                "container_width": container_width or None,
                "content_width": content_width or None,
                "card_radius": card_radius or None,
                "button_radius": button_radius or None,
                "input_radius": input_radius or None,
                "missing_fields": missing_fields,
            },
        },
        container_width=container_width,
        content_width=content_width,
        card_radius=card_radius,
        button_radius=button_radius,
        input_radius=input_radius,
        missing_fields=missing_fields,
    )


def _compact_components_draft(value: dict[str, object] | None) -> dict[str, object | None]:
    draft = empty_card_summary()
    if not value:
        return draft

    draft["container_width"] = _css_size(value.get("container_width")) or None
    draft["content_width"] = _css_size(value.get("content_width")) or None
    draft["card_radius"] = _css_size(value.get("card_radius")) or None
    draft["button_radius"] = _css_size(value.get("button_radius")) or None
    draft["input_radius"] = _css_size(value.get("input_radius")) or None
    return draft


def _css_size(value: Any) -> str:
    compact = string_value(value)
    if not compact:
        return ""
    return compact if len(compact) <= 32 else ""


def _missing_fields(value: Any) -> list[str]:
    allowed = {
        "container_width",
        "content_width",
        "card_radius",
        "button_radius",
        "input_radius",
    }
    if isinstance(value, list):
        return [field for field in value if isinstance(field, str) and field in allowed]
    return []
