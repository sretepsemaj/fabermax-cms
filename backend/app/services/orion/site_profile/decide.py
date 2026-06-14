from __future__ import annotations

from typing import Any

from app.core.logging import append_orion_runtime_event
from app.schemas.orion import OrionSiteProfileDecision, OrionSiteProfileSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.text import string_value
from app.services.orion.site_profile.cards import get_site_profile_card_fallback_answer
from app.services.orion.site_profile.page_context import site_profile_decide_context_for_model


SITE_PROFILE_DECISION_SYSTEM_PROMPT = (
    "You are an Orion decision router for Step 01 Site Profile setup. "
    "Your job is to classify the admin message using the provided Site Profile context. "
    "Do not rewrite drafts. Do not save data. Do not call tools. "
    "Return JSON only. Keep JSON keys and enum values in English."
)

SITE_PROFILE_DECISION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "mode",
        "card_key",
        "target_card_key",
        "target_domain_key",
        "offer_navigation",
        "topic",
        "answer",
        "reason",
        "should_change_draft",
        "confidence",
    ],
    "properties": {
        "mode": {
            "type": "string",
            "enum": [
                "update_card",
                "answer_question",
                "save_card",
                "switch_card",
                "redirect_domain",
                "off_topic",
            ],
        },
        "card_key": {
            "type": ["string", "null"],
            "description": "The active Site Profile card key: site_type or starter_pages.",
        },
        "target_card_key": {
            "type": ["string", "null"],
            "description": "A target card on this Site Profile page when switching cards.",
        },
        "target_domain_key": {
            "type": ["string", "null"],
            "description": "A target CMS domain outside Site Profile, such as site_config, header_nav, pages, media, or footer.",
        },
        "offer_navigation": {
            "type": "boolean",
            "description": "True when the UI should offer a card switch or domain route.",
        },
        "topic": {
            "type": ["string", "null"],
            "description": "Short snake_case topic, such as primary_work, suggested_default_pages, suggested_templates, or logo.",
        },
        "answer": {
            "type": ["string", "null"],
            "description": "Brief admin-facing answer when no value summary should run immediately.",
        },
        "reason": {
            "type": ["string", "null"],
            "description": "Short internal reason for future training data.",
        },
        "should_change_draft": {
            "type": "boolean",
            "description": "True only when the active card draft should be created or updated.",
        },
        "confidence": {
            "type": "string",
            "enum": ["low", "medium", "high"],
        },
    },
}


VALID_MODES = {
    "update_card",
    "answer_question",
    "save_card",
    "switch_card",
    "redirect_domain",
    "off_topic",
}
VALID_CARD_KEYS = {"site_type", "starter_pages"}
VALID_DOMAIN_KEYS = {"site_config", "header_nav", "pages", "media", "footer"}
VALID_CONFIDENCE = {"low", "medium", "high"}

PROPOSAL_TASK_BY_CARD_KEY = {
    "site_type": "site_profile_site_type_summary",
    "starter_pages": "site_profile_starter_pages_summary",
}


def _log_site_profile_decide_payload(
    *,
    message: str,
    card_key: str | None,
    current_card_draft: dict[str, object] | None,
    model_input: dict[str, object],
    request_id: str | None,
    workflow_id: str | None,
) -> None:
    try:
        append_orion_runtime_event(
            domain="site_profile",
            flow="setup",
            step="decide",
            layer="payload",
            event_type="decide.payload.service",
            card_key=card_key,
            request_id=request_id,
            workflow_id=workflow_id,
            input_data={
                "message": message,
                "card_key": card_key,
                "current_card_draft": current_card_draft,
            },
            context={
                "task": model_input.get("task"),
            },
            output_data={
                "model_input": model_input,
            },
        )
    except Exception:
        return


def _log_site_profile_decide_event(
    *,
    message: str,
    current_draft: OrionSiteProfileSummary | None,
    card_key: str | None,
    current_card_draft: dict[str, object] | None,
    model_input: dict[str, object],
    model_result: Any,
    decision: OrionSiteProfileDecision,
    request_id: str | None,
    workflow_id: str | None,
) -> None:
    available_cards = model_input.get("available_cards")
    available_card_keys: list[str] = []
    if isinstance(available_cards, list):
        for item in available_cards:
            if isinstance(item, dict):
                card_value = string_value(item.get("card_key"))
                if card_value:
                    available_card_keys.append(card_value)

    current_location = model_input.get("current_location")
    compact_location = current_location if isinstance(current_location, dict) else {}

    try:
        append_orion_runtime_event(
            domain="site_profile",
            flow="setup",
            step="decide",
            layer="service",
            event_type="decide.service.response",
            card_key=decision.card_key,
            request_id=request_id,
            workflow_id=workflow_id,
            input_data={
                "message": message,
                "card_key": card_key,
                "current_card_draft": current_card_draft,
            },
            context={
                "task": model_input.get("task"),
                "active_card_key": decision.card_key,
                "available_card_keys": available_card_keys,
                "current_location": compact_location,
            },
            output_data={
                "decision": decision,
                "raw_model_output": model_result.output,
                "model_status": model_result.status,
            },
            model={
                "provider": model_result.provider,
                "name": model_result.model,
            },
            metrics={
                "input_tokens": model_result.usage.get("input_tokens", 0),
                "output_tokens": model_result.usage.get("output_tokens", 0),
                "usage": model_result.usage,
            },
            error={"message": model_result.error} if model_result.error else None,
        )
    except Exception:
        return


def _site_profile_decision_model_input(
    *,
    admin_message: str,
    current_draft: OrionSiteProfileSummary | None,
    card_key: str | None = None,
    current_card_draft: dict[str, object] | None = None,
) -> dict[str, object]:
    return site_profile_decide_context_for_model(
        admin_message=admin_message,
        card_key=card_key,
        current_draft=current_draft,
        current_card_draft=current_card_draft,
    )


def _safe_choice(value: str, allowed: set[str], fallback: str) -> str:
    return value if value in allowed else fallback


def _safe_nullable_choice(value: str | None, allowed: set[str]) -> str | None:
    if value in allowed:
        return value
    return None


def _active_card_key(model_input: dict[str, object]) -> str:
    active_card = model_input.get("active_card")
    if isinstance(active_card, dict):
        card_key = string_value(active_card.get("card_key"))
        if card_key in VALID_CARD_KEYS:
            return card_key
    return "site_type"


def _proposal_task_for_card(card_key: str | None) -> str:
    return PROPOSAL_TASK_BY_CARD_KEY.get(card_key or "", PROPOSAL_TASK_BY_CARD_KEY["site_type"])


def _compact_message(value: str) -> str:
    return " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").split())


def _fallback_target_from_message(message: str) -> tuple[str | None, str | None]:
    compact = _compact_message(message)

    card_aliases = {
        "starter page": "starter_pages",
        "starter pages": "starter_pages",
        "template": "starter_pages",
        "templates": "starter_pages",
        "site type": "site_type",
        "business type": "site_type",
        "audience": "site_type",
        "what i do": "site_type",
    }
    for phrase, target in card_aliases.items():
        if phrase in compact:
            return target, None

    domain_aliases = {
        "site name": "site_config",
        "logo": "site_config",
        "color": "site_config",
        "colors": "site_config",
        "font": "site_config",
        "theme": "site_config",
        "seo": "site_config",
        "search": "site_config",
        "header": "header_nav",
        "navigation": "header_nav",
        "nav": "header_nav",
        "menu": "header_nav",
        "page content": "pages",
        "edit page": "pages",
        "media role": "pages",
        "media roles": "pages",
        "image role": "pages",
        "image roles": "pages",
        "hero image": "pages",
        "project image": "pages",
        "service image": "pages",
        "inventory image": "pages",
        "collection": "media",
        "collections": "media",
        "media": "media",
        "image collection": "media",
        "image collections": "media",
        "images": "pages",
        "footer": "footer",
        "bottom": "footer",
    }
    for phrase, target in domain_aliases.items():
        if phrase in compact:
            return None, target

    return None, None


def _fallback_answer(
    message: str,
    *,
    active_card_key: str,
    mode: str,
    topic: str | None,
    target_card_key: str | None,
    target_domain_key: str | None,
    answer: str | None,
) -> tuple[str | None, str | None, str | None, str | None]:
    resolved_topic, fallback_card, fallback_answer = get_site_profile_card_fallback_answer(
        active_card_key,
        message,
        mode=mode,
        topic=topic,
        target_card_key=target_card_key,
    )
    guessed_card, guessed_domain = _fallback_target_from_message(message)
    final_card = target_card_key or _safe_nullable_choice(fallback_card, VALID_CARD_KEYS) or guessed_card
    final_domain = target_domain_key or guessed_domain
    final_answer = answer or fallback_answer

    if final_domain and not final_answer:
        final_answer = (
            f"That belongs to {final_domain.replace('_', ' ').title()}, not Site Profile. "
            "Site Profile handles site type and launch navigation starter pages."
        )
    if final_card and not final_answer and final_card != active_card_key:
        final_answer = (
            f"That belongs to the {final_card.replace('_', ' ').title()} card. "
            "We can switch cards when you are ready."
        )

    return resolved_topic, final_card, final_domain, final_answer


def decide_site_profile_route(
    message: str,
    current_draft: OrionSiteProfileSummary | None = None,
    *,
    card_key: str | None = None,
    current_card_draft: dict[str, object] | None = None,
    request_id: str | None = None,
    workflow_id: str | None = None,
) -> OrionSiteProfileDecision:
    admin_message = str(message or "").strip()
    model_input = _site_profile_decision_model_input(
        admin_message=admin_message,
        current_draft=current_draft,
        card_key=card_key,
        current_card_draft=current_card_draft,
    )
    _log_site_profile_decide_payload(
        message=admin_message,
        card_key=card_key,
        current_card_draft=current_card_draft,
        model_input=model_input,
        request_id=request_id,
        workflow_id=workflow_id,
    )

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_profile_decision",
        json_schema=SITE_PROFILE_DECISION_SCHEMA,
        system_prompt=SITE_PROFILE_DECISION_SYSTEM_PROMPT,
    )
    active_card_key = _active_card_key(model_input)

    if model_result.status == "completed" and model_result.output is not None:
        output = model_result.output
        mode = _safe_choice(string_value(output.get("mode")), VALID_MODES, "off_topic")
        confidence = _safe_choice(string_value(output.get("confidence")), VALID_CONFIDENCE, "low")
        topic = string_value(output.get("topic")) or None
        target_card_key = _safe_nullable_choice(string_value(output.get("target_card_key")) or None, VALID_CARD_KEYS)
        target_domain_key = _safe_nullable_choice(string_value(output.get("target_domain_key")) or None, VALID_DOMAIN_KEYS)
        answer = string_value(output.get("answer")) or None

        topic, target_card_key, target_domain_key, answer = _fallback_answer(
            admin_message,
            active_card_key=active_card_key,
            mode=mode,
            topic=topic,
            target_card_key=target_card_key,
            target_domain_key=target_domain_key,
            answer=answer,
        )

        if mode == "switch_card" and not target_card_key:
            mode = "answer_question" if answer else "off_topic"
        if mode == "redirect_domain" and not target_domain_key:
            mode = "answer_question" if answer else "off_topic"

        should_change_draft = bool(output.get("should_change_draft")) and mode == "update_card"
        offer_navigation = bool(output.get("offer_navigation")) and mode in {"switch_card", "redirect_domain"}

        decision = OrionSiteProfileDecision(
            mode=mode,  # type: ignore[arg-type]
            domain_key="site_profile",
            card_key=string_value(output.get("card_key")) or active_card_key,
            target_card_key=target_card_key,
            target_domain_key=target_domain_key,
            offer_navigation=offer_navigation,
            topic=topic,
            answer=answer,
            message=admin_message,
            proposal_task=_proposal_task_for_card(string_value(output.get("card_key")) or active_card_key),
            reason=string_value(output.get("reason")) or None,
            should_change_draft=should_change_draft,
            confidence=confidence,  # type: ignore[arg-type]
            model_status=model_result.status,
            model_input=None,
            request_id=request_id,
            workflow_id=workflow_id,
        )
        _log_site_profile_decide_event(
            message=admin_message,
            current_draft=current_draft,
            card_key=card_key,
            current_card_draft=current_card_draft,
            model_input=model_input,
            model_result=model_result,
            decision=decision,
            request_id=request_id,
            workflow_id=workflow_id,
        )
        return decision

    topic, target_card_key, target_domain_key, answer = _fallback_answer(
        admin_message,
        active_card_key=active_card_key,
        mode="answer_question",
        topic=None,
        target_card_key=None,
        target_domain_key=None,
        answer=None,
    )

    decision = OrionSiteProfileDecision(
        mode="answer_question" if answer else "off_topic",
        domain_key="site_profile",
        card_key=active_card_key,
        target_card_key=target_card_key,
        target_domain_key=target_domain_key,
        offer_navigation=bool(target_card_key or target_domain_key),
        topic=topic,
        answer=answer,
        message=admin_message,
        proposal_task=_proposal_task_for_card(active_card_key),
        reason="fallback_without_model_output",
        should_change_draft=False,
        confidence="low",
        model_status=model_result.status,
        model_input=None,
        request_id=request_id,
        workflow_id=workflow_id,
    )
    _log_site_profile_decide_event(
        message=admin_message,
        current_draft=current_draft,
        card_key=card_key,
        current_card_draft=current_card_draft,
        model_input=model_input,
        model_result=model_result,
        decision=decision,
        request_id=request_id,
        workflow_id=workflow_id,
    )
    return decision
