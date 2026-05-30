from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteDecision, OrionSiteSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.site._catalog import site_settings_catalog_for_model
from app.services.orion.site_profile._utils import (
    compact_site_settings_summary_context,
    string_value,
)


SITE_DECISION_SYSTEM_PROMPT = (
    "You are an Orion decision router for Step 02 Site Settings setup. "
    "Your job is to decide what the admin message is trying to do. "
    "Do not rewrite drafts. Do not save data. Do not call tools. "
    "Return JSON only. Keep JSON keys and enum values in English."
)

SITE_DECISION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "mode",
        "topic",
        "answer",
        "should_change_draft",
        "confidence",
    ],
    "properties": {
        "mode": {
            "type": "string",
            "enum": [
                "create_summary",
                "update_summary",
                "answer_question",
                "confirm_summary",
                "off_topic",
            ],
        },
        "topic": {
            "type": ["string", "null"],
            "description": "Short snake_case topic, such as site_name, logo, colors, fonts, seo, or theme.",
        },
        "answer": {
            "type": ["string", "null"],
            "description": "Brief admin-facing answer when mode is answer_question or off_topic.",
        },
        "should_change_draft": {
            "type": "boolean",
            "description": "True only when a site settings draft should be created or patched.",
        },
        "confidence": {
            "type": "string",
            "enum": ["low", "medium", "high"],
        },
    },
}


def _site_decision_model_input(
    *,
    admin_message: str,
    current_draft: OrionSiteSummary | None,
) -> dict[str, object]:
    draft_data: dict[str, object] | None = None
    if current_draft is not None:
        draft_data = compact_site_settings_summary_context(current_draft.model_dump())

    return {
        "task": "site_settings_decide",
        "goal": (
            "Classify the admin message before Orion decides whether to answer, "
            "create a summary, update a summary, confirm a summary, or redirect."
        ),
        "step": "site_settings",
        "current_draft": draft_data,
        "field_catalog": site_settings_catalog_for_model(),
        "allowed_modes": [
            "create_summary",
            "update_summary",
            "answer_question",
            "confirm_summary",
            "off_topic",
        ],
        "decision_rules": {
            "create_summary": [
                "Use when there is no current draft and the admin provides site identity details.",
                "Site identity details include site name, logo preference, colors, style words, font preference, or search/SEO description.",
                "Set should_change_draft true.",
            ],
            "update_summary": [
                "Use when a current draft exists and the admin asks to add, remove, replace, or change site name, logo preference, colors, style words, font preference, SEO title, or SEO description.",
                "Also use when the admin asks to change a supported field from field_catalog, such as corner_style.",
                "Examples: make it warmer, use green and yellow, no logo yet, change the name to Thomas Bakery.",
                "Examples for corner_style: make the corners less round, use sharp corners, make corners softer.",
                "If current_draft has missing_fields and the admin says go ahead, you make it, suggest one, fill it in, or similar, use update_summary for fields that can be safely generated.",
                "Set should_change_draft true.",
            ],
            "answer_question": [
                "Use when the admin asks what a visible Step 02 term means or how this setup step works.",
                "Examples: what is a search description, what does SEO mean, what is a logo path, what font should I use.",
                "Answer briefly and set should_change_draft false.",
            ],
            "off_topic": [
                "Use when the admin asks about unrelated topics or fields that belong to other steps.",
                "Examples: weather, starter pages, asset roles, collections, services pages, contact page fields.",
                "Answer briefly by redirecting back to the current Site Settings task or naming the right step.",
                "Set should_change_draft false.",
            ],
            "confirm_summary": [
                "Use when a current draft exists and the admin clearly approves or wants to continue.",
                "Do not use confirm_summary when current_draft has missing_fields unless the admin explicitly says to save anyway.",
                (
                    "Examples: yes, continue, looks good, this is good, looks fine, "
                    "good enough, save it, save these settings, I do not want to "
                    "change anything, no changes, what now."
                ),
                (
                    "If the admin asks what to do next and does not request a real "
                    "explanation or change, treat it as confirm_summary."
                ),
                "Set should_change_draft false.",
            ],
        },
        "output_shape": {
            "mode": "create_summary|update_summary|answer_question|confirm_summary|off_topic",
            "topic": "string|null",
            "answer": "string|null",
            "should_change_draft": "boolean",
            "confidence": "low|medium|high",
        },
        "admin_message": admin_message,
    }


def _safe_choice(value: str, allowed: set[str], fallback: str) -> str:
    return value if value in allowed else fallback


def decide_site_route(
    message: str,
    current_draft: OrionSiteSummary | None = None,
) -> OrionSiteDecision:
    admin_message = str(message or "").strip()
    model_input = _site_decision_model_input(
        admin_message=admin_message,
        current_draft=current_draft,
    )

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_settings_decision",
        json_schema=SITE_DECISION_SCHEMA,
        system_prompt=SITE_DECISION_SYSTEM_PROMPT,
    )

    model_metadata = {
        "model": {
            "provider": model_result.provider,
            "name": model_result.model,
            "usage": model_result.usage,
        },
    }

    if model_result.status == "completed" and model_result.output is not None:
        mode = _safe_choice(
            string_value(model_result.output.get("mode")),
            {
                "create_summary",
                "update_summary",
                "answer_question",
                "confirm_summary",
                "off_topic",
            },
            "off_topic",
        )
        confidence = _safe_choice(
            string_value(model_result.output.get("confidence")),
            {"low", "medium", "high"},
            "low",
        )

        return OrionSiteDecision(
            mode=mode,  # type: ignore[arg-type]
            topic=string_value(model_result.output.get("topic")) or None,
            answer=string_value(model_result.output.get("answer")) or None,
            should_change_draft=bool(model_result.output.get("should_change_draft")),
            confidence=confidence,  # type: ignore[arg-type]
            model_status=model_result.status,
            model_input={**model_input, **model_metadata},
        )

    return OrionSiteDecision(
        mode="off_topic",
        topic=None,
        answer=None,
        should_change_draft=False,
        confidence="low",
        model_status=model_result.status,
        model_input=model_input,
    )
