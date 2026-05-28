from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteProfileIntent, OrionSiteProfileSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_profile._utils import compact_site_profile_summary_context, string_value


SITE_PROFILE_INTENT_SYSTEM_PROMPT = (
    "You are an Orion intent router for Step 01 Site Profile setup. "
    "Classify the admin message against the current site profile summary. "
    "Do not rewrite the summary. Do not save data. If the admin asks what a "
    "term means, answer briefly and set should_update_summary false. Return "
    "JSON only. Keep JSON keys and enum values in English."
)

SITE_PROFILE_INTENT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "kind",
        "topic",
        "answer",
        "should_update_summary",
        "confidence",
    ],
    "properties": {
        "kind": {
            "type": "string",
            "enum": [
                "confirm",
                "clarification_question",
                "correction",
                "new_setup_input",
                "off_topic",
            ],
        },
        "topic": {
            "type": ["string", "null"],
            "description": "Short snake_case topic when relevant, such as hero_image or content_groups.",
        },
        "answer": {
            "type": ["string", "null"],
            "description": "Brief admin-facing answer for clarification_question or off_topic redirect.",
        },
        "should_update_summary": {
            "type": "boolean",
            "description": "True only when the summary should be changed or recreated.",
        },
        "confidence": {
            "type": "string",
            "enum": ["low", "medium", "high"],
        },
    },
}


def _site_profile_intent_model_input(
    *,
    admin_message: str,
    current_summary: OrionSiteProfileSummary | None,
) -> dict[str, object]:
    summary_data: dict[str, object] | None = None
    if current_summary is not None:
        summary_data = compact_site_profile_summary_context(current_summary.model_dump())

    return {
        "task": "site_profile_intent",
        "goal": (
            "Classify what the admin is trying to do in Step 01 before deciding "
            "whether to call the summary endpoint again."
        ),
        "allowed_intents": [
            "confirm",
            "clarification_question",
            "correction",
            "new_setup_input",
            "off_topic",
        ],
        "intent_rules": {
            "confirm": [
                "The admin clearly approves the current summary or wants to continue.",
                "Examples: yes, looks good, continue, that is right.",
            ],
            "clarification_question": [
                "The admin asks what a visible field or term means.",
                "Examples: what is a hero image, what are content groups, what are starter pages.",
                "Answer briefly and set should_update_summary false.",
            ],
            "correction": [
                "The admin wants to change the current summary.",
                "Examples: change content groups to plants and dry goods, remove supplier file, actually I am a painter.",
                "Set should_update_summary true.",
            ],
            "new_setup_input": [
                "The admin is giving initial setup information or replacing the setup with a new business/site type.",
                "Set should_update_summary true.",
            ],
            "off_topic": [
                "The admin asks for something unrelated to Step 01 setup.",
                "Answer with a short redirect to the current setup step and set should_update_summary false.",
            ],
        },
        "output_shape": {
            "kind": "confirm|clarification_question|correction|new_setup_input|off_topic",
            "topic": "string|null",
            "answer": "string|null",
            "should_update_summary": "boolean",
            "confidence": "low|medium|high",
        },
        "current_summary": summary_data,
        "admin_message": admin_message,
    }


def classify_site_profile_intent(
    message: str,
    current_summary: OrionSiteProfileSummary | None = None,
) -> OrionSiteProfileIntent:
    admin_message = str(message or "").strip()
    model_input = _site_profile_intent_model_input(
        admin_message=admin_message,
        current_summary=current_summary,
    )

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_profile_intent",
        json_schema=SITE_PROFILE_INTENT_SCHEMA,
        system_prompt=SITE_PROFILE_INTENT_SYSTEM_PROMPT,
    )

    model_metadata = {
        "model": {
            "provider": model_result.provider,
            "name": model_result.model,
            "usage": model_result.usage,
        },
    }

    if model_result.status == "completed" and model_result.output is not None:
        return OrionSiteProfileIntent(
            kind=string_value(model_result.output.get("kind")) or "new_setup_input",
            topic=string_value(model_result.output.get("topic")) or None,
            answer=string_value(model_result.output.get("answer")) or None,
            should_update_summary=bool(model_result.output.get("should_update_summary")),
            confidence=string_value(model_result.output.get("confidence")) or "low",
            model_status=model_result.status,
            model_input={**model_input, **model_metadata},
        )

    return OrionSiteProfileIntent(
        kind="new_setup_input",
        topic=None,
        answer=None,
        should_update_summary=True,
        confidence="low",
        model_status=model_result.status,
        model_input=model_input,
    )
