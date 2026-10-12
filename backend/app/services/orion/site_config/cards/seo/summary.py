from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteContext, OrionSiteSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_config.cards.seo.contract import (
    card_contract_for_model,
    empty_card_summary,
)
from app.services.orion.site_config.page_context import (
    site_config_page_context_for_model,
)
from app.services.orion.text import string_value

SEO_SUMMARY_SYSTEM_PROMPT = (
    "You are an Orion card summary assistant for Step 02 SEO. "
    "Your job is to extract only the fields allowed by the active card. "
    "Do not answer questions. Do not save data. Do not include unrelated Site Identity & Theme fields. "
    "Return JSON only. Keep JSON keys in English."
)

SEO_SUMMARY_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "seo_title",
        "seo_description",
        "missing_fields",
    ],
    "properties": {
        "seo_title": {"type": ["string", "null"]},
        "seo_description": {"type": ["string", "null"]},
        "missing_fields": {"type": "array", "items": {"type": "string"}},
    },
}


def summarize_seo_card(
    *,
    admin_message: str,
    current_card_draft: dict[str, object] | None = None,
    context: OrionSiteContext | None = None,
    topic: str | None = None,
    proposal_task: str | None = None,
) -> OrionSiteSummary:
    card_contract = card_contract_for_model()
    compact_draft = _compact_seo_draft(current_card_draft)
    model_input = _seo_model_input(
        admin_message=admin_message,
        current_card_draft=compact_draft,
        card_contract=card_contract,
        topic=topic,
        proposal_task=proposal_task,
    )

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_config_seo_summary",
        json_schema=SEO_SUMMARY_SCHEMA,
        system_prompt=SEO_SUMMARY_SYSTEM_PROMPT,
    )

    if model_result.status == "completed" and model_result.output is not None:
        return _summary_from_seo_output(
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

    return _summary_from_seo_output(
        admin_message=admin_message,
        context=context,
        model_input=model_input,
        output=compact_draft,
        model_status=model_result.status,
    )


def _seo_model_input(
    *,
    admin_message: str,
    current_card_draft: dict[str, object | None],
    card_contract: dict[str, Any],
    topic: str | None,
    proposal_task: str | None,
) -> dict[str, object]:
    compact_input = {
        "task": proposal_task or "site_config_seo_summary",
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
            "seo_title": "string|null",
            "seo_description": "string|null",
            "missing_fields": ["seo_title|seo_description"],
        },
        "proposal_handoff": {
            "card_key": "seo",
            "focus_topic": topic,
            "required_fields": [],
        },
        "rules": {
            "card_boundary": [
                "Extract only seo_title and seo_description.",
                "Do not extract logo, site name, fonts, colors, layout, starter pages, contact details, or per-page content.",
                "Preserve current_card_draft values unless the admin clearly changes or removes them.",
            ],
            "safe_defaults": [
                "If the admin asks Orion to choose, draft a clear SEO title and concise search description from the admin message and current draft.",
                "Do not invent claims, locations, services, credentials, or guarantees the admin did not provide.",
                "Prefer plain language over marketing hype.",
            ],
            "missing_fields": [
                "This card can be skipped if the admin does not care about SEO defaults yet.",
                "Only mark seo_title or seo_description missing when the admin clearly wants SEO configured but does not provide enough detail and did not ask Orion to choose.",
            ],
        },
        "admin_message": admin_message,
        "topic": topic,
    }

    if proposal_task == "site_config_seo_summary":
        return compact_input

    return {
        **compact_input,
        "page_context": site_config_page_context_for_model(),
    }


def _summary_from_seo_output(
    *,
    admin_message: str,
    context: OrionSiteContext | None,
    model_input: dict[str, object],
    output: dict[str, Any],
    model_status: str,
) -> OrionSiteSummary:
    seo_title = _seo_text(output.get("seo_title"), max_length=90)
    seo_description = _seo_text(output.get("seo_description"), max_length=180)
    missing_fields = _missing_fields(output.get("missing_fields"))

    return OrionSiteSummary(
        admin_message=admin_message,
        context=context,
        model_status=model_status,
        model_input={
            **model_input,
            "card_key": "seo",
            "card_summary": {
                "seo_title": seo_title or None,
                "seo_description": seo_description or None,
                "missing_fields": missing_fields,
            },
        },
        seo_title=seo_title,
        seo_description=seo_description,
        missing_fields=missing_fields,
    )


def _compact_seo_draft(value: dict[str, object] | None) -> dict[str, object | None]:
    draft = empty_card_summary()
    if not value:
        return draft

    draft["seo_title"] = _seo_text(value.get("seo_title"), max_length=90) or None
    draft["seo_description"] = _seo_text(value.get("seo_description"), max_length=180) or None
    return draft


def _seo_text(value: Any, *, max_length: int) -> str:
    compact = " ".join(string_value(value).split())
    if not compact:
        return ""
    return compact[:max_length].rstrip()


def _missing_fields(value: Any) -> list[str]:
    allowed = {"seo_title", "seo_description"}
    if isinstance(value, list):
        return [field for field in value if isinstance(field, str) and field in allowed]
    return []
