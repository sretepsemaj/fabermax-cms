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


def _compact_message(value: str) -> str:
    return " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").split())


def _topic_from_message(message: str, topic: str | None = None) -> str | None:
    compact = _compact_message(message)
    normalized_topic = _compact_message(topic or "")

    if normalized_topic in {"seo", "seo title", "search description", "seo description"}:
        return "seo_description"
    if normalized_topic in {"font", "fonts", "font preference", "typography"}:
        return "font_preference"
    if normalized_topic in {"logo", "logo preference", "logo path"}:
        return "logo_preference"
    if normalized_topic in {"corner", "corners", "corner style", "radius"}:
        return "corner_style"

    if "search description" in compact or "seo description" in compact:
        return "seo_description"
    if "seo" in compact:
        return "seo_title"
    if "font" in compact or "typography" in compact:
        return "font_preference"
    if "logo" in compact:
        return "logo_preference"
    if "corner" in compact or "rounded" in compact or "radius" in compact:
        return "corner_style"
    if "starter page" in compact or "starter pages" in compact or "page" in compact:
        return "starter_pages"
    if "asset role" in compact or "asset roles" in compact or "collection" in compact:
        return "site_profile"
    if "contact" in compact and ("phone" in compact or "email" in compact or "address" in compact):
        return "contact_details"
    if "weather" in compact or "temperature" in compact or "forecast" in compact:
        return "weather"

    return topic


def _fallback_answer(message: str, *, mode: str, topic: str | None) -> tuple[str | None, str | None]:
    resolved_topic = _topic_from_message(message, topic)

    answers = {
        "seo_description": (
            "A search description is the short sentence search engines or link previews may show under your site title. "
            "For this step, I can draft one from your business name and style."
        ),
        "seo_title": (
            "An SEO title is the default title search engines may show for the site. "
            "A clear choice is usually the site name plus the main business type."
        ),
        "font_preference": (
            "The font setting controls the general typography direction for the site. "
            "You can use a broad style like sans-serif, or a named font like Montserrat."
        ),
        "logo_preference": (
            "The logo setting tells Orion whether you have a logo now, do not have one, or want to add one later. "
            "The actual logo file can be handled in the asset/settings flow."
        ),
        "corner_style": (
            "Corner style controls how sharp or rounded buttons, inputs, and panels feel. "
            "Use Square for sharp corners, Soft for subtle corners, or Rounded for a friendlier look."
        ),
        "starter_pages": (
            "Starter pages belong to the site structure step, not Site Settings. "
            "This step is only for the site name, branding, colors, fonts, and search basics."
        ),
        "site_profile": (
            "Asset roles and collections belong to the Site Profile setup. "
            "This step is only for branding, theme, typography, and search basics."
        ),
        "contact_details": (
            "Phone, email, address, and contact details belong to the Contact page step. "
            "This step is only for the global site name, branding, colors, fonts, and search basics."
        ),
        "weather": (
            "I can help with Site Settings here, but weather is outside this setup step. "
            "Tell me the site name, branding feel, colors, logo preference, font, or search description ideas."
        ),
    }

    answer = answers.get(resolved_topic or "")
    if answer:
        return resolved_topic, answer

    if mode == "off_topic":
        return resolved_topic, (
            "I can help with Site Settings here: site name, branding feel, colors, logo preference, font, "
            "and search description. That request belongs outside this step."
        )

    if mode == "answer_question":
        return resolved_topic, (
            "This step sets the global site identity: name, branding feel, colors, logo preference, font, "
            "and search description."
        )

    return resolved_topic, None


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
        topic = string_value(model_result.output.get("topic")) or None
        answer = string_value(model_result.output.get("answer")) or None
        if mode in {"answer_question", "off_topic"} and not answer:
            topic, answer = _fallback_answer(admin_message, mode=mode, topic=topic)

        return OrionSiteDecision(
            mode=mode,  # type: ignore[arg-type]
            topic=topic,
            answer=answer,
            should_change_draft=bool(model_result.output.get("should_change_draft")),
            confidence=confidence,  # type: ignore[arg-type]
            model_status=model_result.status,
            model_input={**model_input, **model_metadata},
        )

    topic, answer = _fallback_answer(admin_message, mode="off_topic", topic=None)

    return OrionSiteDecision(
        mode="off_topic",
        topic=topic,
        answer=answer,
        should_change_draft=False,
        confidence="low",
        model_status=model_result.status,
        model_input=model_input,
    )
