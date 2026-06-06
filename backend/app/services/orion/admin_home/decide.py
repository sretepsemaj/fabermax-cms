from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionAdminHomeDecision
from app.services.orion.admin_home.context_select import get_admin_home_topic_owner
from app.services.orion.admin_home.domain_context import admin_home_domain_context_for_model
from app.services.orion.admin_home.steps import get_admin_home_step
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
        "offer_navigation",
        "route",
        "action_label",
        "reason",
        "confidence",
    ],
    "properties": {
        "mode": {
            "type": "string",
            "enum": ["answer_question", "offer_navigation", "route", "unknown"],
        },
        "target_step_key": {
            "type": ["string", "null"],
            "description": "Visible setup step key, such as site_profile, site_config, header_nav, pages, media, or footer.",
        },
        "topic": {
            "type": ["string", "null"],
            "description": "Short snake_case topic such as logo, colors, navigation, images, footer, or publishing.",
        },
        "answer": {
            "type": ["string", "null"],
            "description": "Brief admin-facing answer.",
        },
        "offer_navigation": {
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
        "domain_context": admin_home_domain_context_for_model(admin_message),
        "allowed_modes": ["answer_question", "offer_navigation", "route", "unknown"],
        "decision_rules": {
            "answer_question": [
                "Use when the admin asks what a step or setup topic means.",
                "Use selected_context when present so the answer uses the right CMS vocabulary.",
                "Answer at the admin-home map level, but include useful plain-language detail from selected_context.",
                "If a topic belongs to a later step, explain which step owns it and what that step is for.",
            ],
            "offer_navigation": [
                "Use when the admin is interested in a step but has not clearly asked to go there.",
                "Set offer_navigation true and include the matching route/action_label.",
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
            "mode": "answer_question|offer_navigation|route|unknown",
            "target_step_key": "site_profile|site_config|header_nav|pages|media|footer|null",
            "topic": "string|null",
            "answer": "string|null",
            "offer_navigation": "boolean",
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
        "site identity": "site_config",
        "identity": "site_config",
        "theme": "site_config",
        "branding": "site_config",
        "header": "header_nav",
        "navigation": "header_nav",
        "nav": "header_nav",
        "menu": "header_nav",
        "pages": "pages",
        "page": "pages",
        "media": "media",
        "images": "media",
        "uploads": "media",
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
    aliases = {
        "site_identity": "site_config",
        "header": "header_nav",
    }
    normalized_topic = aliases.get(topic, topic)
    if normalized_topic in {"site_profile", "site_config", "header_nav", "pages", "media", "footer"}:
        return normalized_topic

    owner = get_admin_home_topic_owner(normalized_topic)
    if owner == "contact_page":
        return "pages"
    if owner in {"site_profile", "site_config", "header_nav", "pages", "media", "footer"}:
        return owner

    return None


def _selected_context_value(model_input: dict[str, object], key: str) -> str | None:
    domain_context = model_input.get("domain_context")
    if not isinstance(domain_context, dict):
        return None
    selected_context = domain_context.get("selected_context")
    if not isinstance(selected_context, dict):
        return None
    return string_value(selected_context.get(key)) or None


def _selected_topic_and_step(model_input: dict[str, object]) -> tuple[str | None, str | None]:
    topic = _selected_context_value(model_input, "topic_key")
    step_key = _selected_context_value(model_input, "page_key") or _selected_context_value(model_input, "domain_key")
    if step_key == "contact_page":
        step_key = "pages"
    if step_key in {"site_profile", "site_config", "header_nav", "pages", "media", "footer"}:
        return topic, step_key
    return topic, _step_key_from_topic(topic)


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
        offer_navigation=bool(route),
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
        selected_topic, selected_step_key = _selected_topic_and_step(model_input)
        mode = _safe_choice(
            string_value(model_result.output.get("mode")),
            {"answer_question", "offer_navigation", "route", "unknown"},
            "unknown",
        )
        confidence = _safe_choice(
            string_value(model_result.output.get("confidence")),
            {"low", "medium", "high"},
            "low",
        )
        topic = _topic_from_message(
            admin_message,
            string_value(model_result.output.get("topic")) or selected_topic,
        )
        target_step_key = (
            string_value(model_result.output.get("target_step_key"))
            or selected_step_key
            or _step_key_from_topic(topic)
        )
        route, action_label = _route_data_for_step(target_step_key)
        answer = string_value(model_result.output.get("answer")) or None
        if not answer:
            topic, target_step_key, answer = _fallback_answer(admin_message, topic=topic)
            route, action_label = _route_data_for_step(target_step_key)

        offer_navigation = bool(model_result.output.get("offer_navigation")) and bool(route)
        if mode == "route" and route:
            offer_navigation = True
        if mode == "offer_navigation" and route:
            offer_navigation = True

        return OrionAdminHomeDecision(
            mode=mode,  # type: ignore[arg-type]
            target_step_key=target_step_key,
            topic=topic,
            answer=answer,
            offer_navigation=offer_navigation,
            route=route if offer_navigation else None,
            action_label=action_label if offer_navigation else None,
            reason=string_value(model_result.output.get("reason")) or None,
            confidence=confidence,  # type: ignore[arg-type]
            model_status=model_result.status,
            model_input={**model_input, **model_metadata},
        )

    selected_topic, selected_step_key = _selected_topic_and_step(model_input)
    topic, target_step_key, answer = _fallback_answer(admin_message, topic=selected_topic)
    target_step_key = target_step_key or selected_step_key
    route, action_label = _route_data_for_step("site_profile" if _is_start_request(admin_message) else target_step_key)
    should_route = _is_start_request(admin_message) and bool(route)

    return OrionAdminHomeDecision(
        mode="route" if should_route else "answer_question",
        target_step_key="site_profile" if should_route else target_step_key,
        topic=topic,
        answer="Let’s start with Step 01: Site Profile." if should_route else answer,
        offer_navigation=should_route,
        route=route if should_route else None,
        action_label=action_label if should_route else None,
        reason="model_unavailable_admin_home_fallback",
        confidence="low",
        model_status=model_result.status,
        model_input=model_input,
    )
