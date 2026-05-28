from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteProfileDecision, OrionSiteProfileSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_profile._utils import compact_site_profile_summary_context, string_value


SITE_PROFILE_DECISION_SYSTEM_PROMPT = (
    "You are an Orion decision router for Step 01 Site Profile setup. "
    "Your job is to decide what the admin message is trying to do. "
    "Do not rewrite drafts. Do not save data. Do not call tools. "
    "Return JSON only. Keep JSON keys and enum values in English."
)

SITE_PROFILE_DECISION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "mode",
        "operation",
        "topic",
        "answer",
        "should_change_draft",
        "confidence",
    ],
    "properties": {
        "mode": {
            "type": "string",
            "enum": [
                "site_profile_update",
                "admin_help",
                "off_topic",
                "normal_chat",
            ],
        },
        "operation": {
            "type": "string",
            "enum": [
                "create_draft",
                "patch_draft",
                "answer_question",
                "redirect_to_step",
                "confirm_draft",
                "unknown",
            ],
        },
        "topic": {
            "type": ["string", "null"],
            "description": "Short snake_case topic, such as starter_pages, hero_image, or content_groups.",
        },
        "answer": {
            "type": ["string", "null"],
            "description": "Brief admin-facing answer when operation is answer_question or redirect_to_step.",
        },
        "should_change_draft": {
            "type": "boolean",
            "description": "True only when a draft should be created or patched.",
        },
        "confidence": {
            "type": "string",
            "enum": ["low", "medium", "high"],
        },
    },
}


def _site_profile_decision_model_input(
    *,
    admin_message: str,
    current_draft: OrionSiteProfileSummary | None,
) -> dict[str, object]:
    draft_data: dict[str, object] | None = None
    if current_draft is not None:
        draft_data = compact_site_profile_summary_context(current_draft.model_dump())

    return {
        "task": "site_profile_decide",
        "goal": (
            "Classify the admin message before Orion decides whether to answer, "
            "create a draft, patch a draft, confirm a draft, or redirect."
        ),
        "step": "site_profile",
        "current_draft": draft_data,
        "allowed_modes": [
            "site_profile_update",
            "admin_help",
            "off_topic",
            "normal_chat",
        ],
        "allowed_operations": [
            "create_draft",
            "patch_draft",
            "answer_question",
            "redirect_to_step",
            "confirm_draft",
            "unknown",
        ],
        "decision_rules": {
            "create_draft": [
                "Use when there is no current draft and the admin describes what they do or what kind of website they need.",
                "Set mode site_profile_update and should_change_draft true.",
            ],
            "patch_draft": [
                "Use when a current draft exists and the admin asks to add, remove, replace, or change starter pages, asset roles, collections, site type, business type, work, or audience.",
                "Examples: add an About page, remove Gallery, change collections to cakes and cookies, actually I am a painter.",
                "Set mode site_profile_update and should_change_draft true.",
            ],
            "answer_question": [
                "Use when the admin asks what a visible Step 01 term means or how this setup step works.",
                "Examples: what is a hero image, what are content groups, what is this for.",
                "Answer briefly and set should_change_draft false.",
            ],
            "redirect_to_step": [
                "Use when the admin asks about unrelated topics or fields that belong to later steps.",
                "Examples: weather, phone number, colors, fonts, SEO, logo, address.",
                "Answer briefly by redirecting back to the current Site Profile task.",
                "Set should_change_draft false.",
            ],
            "confirm_draft": [
                "Use when a current draft exists and the admin clearly approves or wants to continue.",
                (
                    "Examples: yes, continue, looks good, this is good, looks fine, "
                    "good enough, save it, save this setup, I do not want to change "
                    "anything, no changes, what now."
                ),
                (
                    "If the admin asks what to do next and does not request a real "
                    "explanation or change, treat it as confirm_draft."
                ),
                "Set should_change_draft false.",
            ],
            "normal_chat": [
                "Use only for harmless conversational messages that are not a question, not setup input, not a correction, and not confirmation.",
                "Set operation unknown and should_change_draft false.",
            ],
        },
        "output_shape": {
            "mode": "site_profile_update|admin_help|off_topic|normal_chat",
            "operation": "create_draft|patch_draft|answer_question|redirect_to_step|confirm_draft|unknown",
            "topic": "string|null",
            "answer": "string|null",
            "should_change_draft": "boolean",
            "confidence": "low|medium|high",
        },
        "admin_message": admin_message,
    }


def _safe_choice(value: str, allowed: set[str], fallback: str) -> str:
    return value if value in allowed else fallback


def decide_site_profile_route(
    message: str,
    current_draft: OrionSiteProfileSummary | None = None,
) -> OrionSiteProfileDecision:
    admin_message = str(message or "").strip()
    model_input = _site_profile_decision_model_input(
        admin_message=admin_message,
        current_draft=current_draft,
    )

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_profile_decision",
        json_schema=SITE_PROFILE_DECISION_SCHEMA,
        system_prompt=SITE_PROFILE_DECISION_SYSTEM_PROMPT,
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
            {"site_profile_update", "admin_help", "off_topic", "normal_chat"},
            "normal_chat",
        )
        operation = _safe_choice(
            string_value(model_result.output.get("operation")),
            {
                "create_draft",
                "patch_draft",
                "answer_question",
                "redirect_to_step",
                "confirm_draft",
                "unknown",
            },
            "unknown",
        )
        confidence = _safe_choice(
            string_value(model_result.output.get("confidence")),
            {"low", "medium", "high"},
            "low",
        )

        return OrionSiteProfileDecision(
            mode=mode,  # type: ignore[arg-type]
            operation=operation,  # type: ignore[arg-type]
            topic=string_value(model_result.output.get("topic")) or None,
            answer=string_value(model_result.output.get("answer")) or None,
            should_change_draft=bool(model_result.output.get("should_change_draft")),
            confidence=confidence,  # type: ignore[arg-type]
            model_status=model_result.status,
            model_input={**model_input, **model_metadata},
        )

    return OrionSiteProfileDecision(
        mode="normal_chat",
        operation="unknown",
        topic=None,
        answer=None,
        should_change_draft=False,
        confidence="low",
        model_status=model_result.status,
        model_input=model_input,
    )
