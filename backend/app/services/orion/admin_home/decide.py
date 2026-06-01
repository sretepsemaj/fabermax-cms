from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionAdminHomeDecision
from app.services.orion.admin_home.page_context import admin_home_page_context_for_model
from app.services.orion.admin_home.steps import (
    compact_admin_home_steps_for_model,
    get_admin_home_step,
)
from app.services.orion.admin_home.topic_hints import ADMIN_HOME_TOPIC_HINTS
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_profile._utils import string_value


ADMIN_HOME_DECISION_SYSTEM_PROMPT = (
    "You are an Orion decision router for the Admin Home setup map. "
    "Your job is to answer questions about the visible setup steps or route the admin to a step. "
    "Do not collect setup values. Do not save data. Do not create summaries. "
    "Return JSON only. Keep JSON keys and enum values in English."
)

ADMIN_HOME_DECISION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "mode",
        "target_step_key",
        "topic",
        "answer",
        "offer_route",
        "route",
        "action_label",
        "reason",
        "confidence",
    ],
    "properties": {
        "mode": {
            "type": "string",
            "enum": ["answer_question", "offer_route", "route", "unknown"],
        },
        "target_step_key": {
            "type": ["string", "null"],
            "description": "Visible setup step key, such as site_profile, site_identity, header, pages, assets, or footer.",
        },
        "topic": {
            "type": ["string", "null"],
            "description": "Short snake_case topic such as logo, colors, navigation, images, footer, or publishing.",
        },
        "answer": {
            "type": ["string", "null"],
            "description": "Brief admin-facing answer.",
        },
        "offer_route": {
            "type": "boolean",
            "description": "True when the UI should offer a route button to a visible setup step.",
        },
        "route": {
            "type": ["string", "null"],
            "description": "Route for target_step_key when a route is offered.",
        },
        "action_label": {
            "type": ["string", "null"],
            "description": "Button label for route, such as Start Step 01 or Edit Header.",
        },
        "reason": {
            "type": ["string", "null"],
            "description": "Short internal reason for future training data.",
        },
        "confidence": {
            "type": "string",
            "enum": ["low", "medium", "high"],
        },
    },
}


def _admin_home_decision_model_input(admin_message: str) -> dict[str, object]:
    return {
        "task": "admin_home_decide",
        "goal": (
            "Classify an admin message on the Admin Home setup map. "
            "Answer general setup questions, identify the relevant visible step, or route to a setup step."
        ),
        "page_context": admin_home_page_context_for_model(),
        "compact_steps": compact_admin_home_steps_for_model(),
        "allowed_modes": ["answer_question", "offer_route", "route", "unknown"],
        "decision_rules": {
            "answer_question": [
                "Use when the admin asks what a step or setup topic means.",
                "Answer at the admin-home map level, not deep editor detail.",
                "If a topic belongs to a later step, explain that the later step can answer in more detail.",
            ],
            "offer_route": [
                "Use when the admin is interested in a step but has not clearly asked to go there.",
                "Set offer_route true and include the matching route/action_label.",
            ],
            "route": [
                "Use when the admin clearly asks to start, continue, open, go to, or edit a visible step.",
                "For generic start/get started requests, route to site_profile.",
            ],
            "unknown": [
                "Use when the message is unrelated to the admin setup map.",
                "Briefly redirect the admin back to the setup steps.",
            ],
        },
        "output_shape": {
            "mode": "answer_question|offer_route|route|unknown",
            "target_step_key": "string|null",
            "topic": "string|null",
            "answer": "string|null",
            "offer_route": "boolean",
            "route": "string|null",
            "action_label": "string|null",
            "reason": "string|null",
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

    topic_aliases = {
        "site profile": "site_profile",
        "profile": "site_profile",
        "site identity": "site_identity",
        "identity": "site_identity",
        "theme": "site_identity",
        "branding": "site_identity",
        "header": "header",
        "navigation": "header",
        "nav": "header",
        "menu": "header",
        "pages": "pages",
        "page": "pages",
        "assets": "assets",
        "asset": "assets",
        "images": "assets",
        "uploads": "assets",
        "footer": "footer",
        "bottom": "footer",
        "launch": "publishing",
        "publish": "publishing",
    }

    if normalized_topic in topic_aliases:
        return topic_aliases[normalized_topic]

    for phrase, resolved in topic_aliases.items():
        if phrase in compact:
            return resolved

    if "seo" in compact or "search" in compact:
        return "seo"
    if "logo" in compact:
        return "logo"
    if "color" in compact:
        return "colors"
    if "font" in compact or "typography" in compact:
        return "fonts"
    if "social" in compact:
        return "social_links"

    return topic


def _step_key_from_topic(topic: str | None) -> str | None:
    if not topic:
        return None
    if topic in {"site_profile", "site_identity", "header", "pages", "assets", "footer"}:
        return topic

    hint = ADMIN_HOME_TOPIC_HINTS.get(topic)
    if hint:
        return string_value(hint.get("belongs_to_step_key")) or None

    return None


def _route_data_for_step(step_key: str | None) -> tuple[str | None, str | None]:
    step = get_admin_home_step(step_key)
    if not step:
        return None, None
    return string_value(step.get("route")) or None, string_value(step.get("action_label")) or None


def _fallback_answer(message: str, *, topic: str | None) -> tuple[str | None, str | None, str | None]:
    resolved_topic = _topic_from_message(message, topic)
    step_key = _step_key_from_topic(resolved_topic)
    step = get_admin_home_step(step_key)

    if step:
        title = string_value(step.get("title")) or "this step"
        description = string_value(step.get("short_description"))
        return resolved_topic, step_key, (
            f"{title} is part of the setup path. {description} "
            "When we get to that step, I can help with more detailed questions."
        )

    hint = ADMIN_HOME_TOPIC_HINTS.get(resolved_topic or "")
    if hint:
        answer = " ".join(
            part
            for part in [
                string_value(hint.get("general_answer")),
                string_value(hint.get("defer_message")),
            ]
            if part
        )
        return resolved_topic, _step_key_from_topic(resolved_topic), answer

    return resolved_topic, None, (
        "This admin home page is the setup map for the site. "
        "You can ask about a step, or we can start with Step 01: Site Profile."
    )


def _is_start_request(message: str) -> bool:
    compact = _compact_message(message)
    return any(
        phrase in compact
        for phrase in [
            "start",
            "get started",
            "begin",
            "step 01",
            "step one",
            "site profile",
            "first step",
        ]
    )


def _start_step_one_decision(
    *,
    model_status: str,
    model_input: dict[str, object],
    model_metadata: dict[str, object] | None = None,
    reason: str = "deterministic_start_request",
) -> OrionAdminHomeDecision:
    route, action_label = _route_data_for_step("site_profile")
    return OrionAdminHomeDecision(
        mode="route",
        target_step_key="site_profile",
        topic="site_profile",
        answer="Let’s start with Step 01: Site Profile.",
        offer_route=bool(route),
        route=route,
        action_label=action_label,
        reason=reason,
        confidence="high",
        model_status=model_status,
        model_input={**model_input, **(model_metadata or {})},
    )


def decide_admin_home_route(message: str) -> OrionAdminHomeDecision:
    admin_message = str(message or "").strip()
    model_input = _admin_home_decision_model_input(admin_message)
    if _is_start_request(admin_message):
        return _start_step_one_decision(
            model_status="skipped",
            model_input=model_input,
            reason="deterministic_start_request_before_model",
        )

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_admin_home_decision",
        json_schema=ADMIN_HOME_DECISION_SCHEMA,
        system_prompt=ADMIN_HOME_DECISION_SYSTEM_PROMPT,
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
            {"answer_question", "offer_route", "route", "unknown"},
            "unknown",
        )
        confidence = _safe_choice(
            string_value(model_result.output.get("confidence")),
            {"low", "medium", "high"},
            "low",
        )
        topic = _topic_from_message(
            admin_message,
            string_value(model_result.output.get("topic")) or None,
        )
        target_step_key = string_value(model_result.output.get("target_step_key")) or _step_key_from_topic(topic)
        route, action_label = _route_data_for_step(target_step_key)
        answer = string_value(model_result.output.get("answer")) or None
        if not answer:
            topic, target_step_key, answer = _fallback_answer(admin_message, topic=topic)
            route, action_label = _route_data_for_step(target_step_key)

        offer_route = bool(model_result.output.get("offer_route")) and bool(route)
        if mode == "route" and route:
            offer_route = True
        if mode == "offer_route" and route:
            offer_route = True

        return OrionAdminHomeDecision(
            mode=mode,  # type: ignore[arg-type]
            target_step_key=target_step_key,
            topic=topic,
            answer=answer,
            offer_route=offer_route,
            route=route if offer_route else None,
            action_label=action_label if offer_route else None,
            reason=string_value(model_result.output.get("reason")) or None,
            confidence=confidence,  # type: ignore[arg-type]
            model_status=model_result.status,
            model_input={**model_input, **model_metadata},
        )

    topic, target_step_key, answer = _fallback_answer(admin_message, topic=None)
    route, action_label = _route_data_for_step("site_profile" if _is_start_request(admin_message) else target_step_key)
    should_route = _is_start_request(admin_message) and bool(route)

    return OrionAdminHomeDecision(
        mode="route" if should_route else "answer_question",
        target_step_key="site_profile" if should_route else target_step_key,
        topic=topic,
        answer="Let’s start with Step 01: Site Profile." if should_route else answer,
        offer_route=should_route,
        route=route if should_route else None,
        action_label=action_label if should_route else None,
        reason="model_unavailable_admin_home_fallback",
        confidence="low",
        model_status=model_result.status,
        model_input=model_input,
    )
