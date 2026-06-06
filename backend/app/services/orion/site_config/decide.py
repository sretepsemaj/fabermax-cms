from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteDecision, OrionSiteSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.site_config.cards import get_site_config_card_fallback_answer
from app.services.orion.site_config.page_context import site_config_decide_context_for_model
from app.services.orion.text import string_value


SITE_CONFIG_DECISION_SYSTEM_PROMPT = (
    "You are an Orion decision router for Step 02 Site Identity & Theme setup. "
    "Your job is to classify the admin message using the provided Site Identity & Theme context. "
    "Do not rewrite drafts. Do not save data. Do not call tools. "
    "Return JSON only. Keep JSON keys and enum values in English."
)

SITE_CONFIG_DECISION_SCHEMA: dict[str, Any] = {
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
            "description": "The active Site Identity & Theme card key: branding, typography, theme, components, or seo.",
        },
        "target_card_key": {
            "type": ["string", "null"],
            "description": "A target card on this Site Identity & Theme page when switching cards.",
        },
        "target_domain_key": {
            "type": ["string", "null"],
            "description": "A target CMS domain outside Site Identity & Theme, such as site_profile, header_nav, pages, media, footer, or contact_page.",
        },
        "offer_navigation": {
            "type": "boolean",
            "description": "True when the UI should offer a card switch or domain route.",
        },
        "topic": {
            "type": ["string", "null"],
            "description": "Short snake_case topic, such as site_name, logo, colors, fonts, seo, or theme.",
        },
        "answer": {
            "type": ["string", "null"],
            "description": "Brief admin-facing answer when no draft update should run immediately.",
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
VALID_CARD_KEYS = {"branding", "typography", "theme", "components", "seo"}
VALID_DOMAIN_KEYS = {"site_profile", "header_nav", "pages", "media", "footer", "contact_page"}
VALID_CONFIDENCE = {"low", "medium", "high"}


def _site_config_decision_model_input(
    *,
    admin_message: str,
    current_draft: OrionSiteSummary | None,
    card_key: str | None = None,
    current_card_draft: dict[str, object] | None = None,
    saved_card_values: dict[str, object] | None = None,
) -> dict[str, object]:
    return site_config_decide_context_for_model(
        admin_message=admin_message,
        card_key=card_key,
        current_draft=current_draft,
        current_card_draft=current_card_draft,
        saved_card_values=saved_card_values,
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
    return "branding"


def _compact_message(value: str) -> str:
    return " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").split())


def _fallback_target_from_message(message: str) -> tuple[str | None, str | None]:
    compact = _compact_message(message)

    card_aliases = {
        "branding": "branding",
        "site name": "branding",
        "logo": "branding",
        "typography": "typography",
        "font": "typography",
        "fonts": "typography",
        "theme": "theme",
        "color": "theme",
        "colors": "theme",
        "components": "components",
        "button": "components",
        "radius": "components",
        "seo": "seo",
        "search": "seo",
        "search description": "seo",
    }
    for phrase, target in card_aliases.items():
        if phrase in compact:
            return target, None

    domain_aliases = {
        "starter page": "site_profile",
        "starter pages": "site_profile",
        "template": "site_profile",
        "templates": "site_profile",
        "media role": "site_profile",
        "media roles": "site_profile",
        "collection": "site_profile",
        "collections": "site_profile",
        "header": "header_nav",
        "navigation": "header_nav",
        "nav": "header_nav",
        "menu": "header_nav",
        "page content": "pages",
        "edit page": "pages",
        "footer": "footer",
        "bottom": "footer",
        "contact": "contact_page",
        "phone": "contact_page",
        "email": "contact_page",
        "address": "contact_page",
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
    resolved_topic, fallback_card, fallback_answer = get_site_config_card_fallback_answer(
        active_card_key,
        message,
        mode=mode,
        topic=topic,
        target_card_key=target_card_key,
    )
    guessed_card, guessed_domain = _fallback_target_from_message(message)
    final_card = target_card_key or _safe_nullable_choice(fallback_card, VALID_CARD_KEYS) or guessed_card
    final_domain = target_domain_key or _safe_nullable_choice(guessed_domain, VALID_DOMAIN_KEYS)
    final_answer = answer or fallback_answer

    if final_domain and not final_answer:
        final_answer = (
            f"That belongs to {final_domain.replace('_', ' ').title()}, not Site Identity & Theme. "
            "This step handles branding, typography, colors, components, and SEO defaults."
        )
    if final_card and not final_answer and final_card != active_card_key:
        final_answer = (
            f"That belongs to the {final_card.replace('_', ' ').title()} card. "
            "We can switch cards when you are ready."
        )

    return resolved_topic, final_card, final_domain, final_answer


def decide_site_config_route(
    message: str,
    current_draft: OrionSiteSummary | None = None,
    card_key: str | None = None,
    current_card_draft: dict[str, object] | None = None,
    saved_card_values: dict[str, object] | None = None,
) -> OrionSiteDecision:
    admin_message = str(message or "").strip()
    model_input = _site_config_decision_model_input(
        admin_message=admin_message,
        current_draft=current_draft,
        card_key=card_key,
        current_card_draft=current_card_draft,
        saved_card_values=saved_card_values,
    )

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_config_decision",
        json_schema=SITE_CONFIG_DECISION_SCHEMA,
        system_prompt=SITE_CONFIG_DECISION_SYSTEM_PROMPT,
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
            VALID_MODES,
            "off_topic",
        )
        confidence = _safe_choice(
            string_value(model_result.output.get("confidence")),
            VALID_CONFIDENCE,
            "low",
        )
        topic = string_value(model_result.output.get("topic")) or None
        active_card_key = _active_card_key(model_input)
        response_card_key = _safe_nullable_choice(
            string_value(model_result.output.get("card_key")) or active_card_key,
            VALID_CARD_KEYS,
        ) or active_card_key
        target_card_key = _safe_nullable_choice(
            string_value(model_result.output.get("target_card_key")) or None,
            VALID_CARD_KEYS,
        )
        target_domain_key = _safe_nullable_choice(
            string_value(model_result.output.get("target_domain_key")) or None,
            VALID_DOMAIN_KEYS,
        )
        offer_navigation = bool(model_result.output.get("offer_navigation")) and bool(target_card_key or target_domain_key)
        answer = string_value(model_result.output.get("answer")) or None
        reason = string_value(model_result.output.get("reason")) or None

        if mode in {"answer_question", "switch_card", "redirect_domain", "off_topic"}:
            topic, target_card_key, target_domain_key, answer = _fallback_answer(
                admin_message,
                active_card_key=active_card_key,
                mode=mode,
                topic=topic,
                target_card_key=target_card_key,
                target_domain_key=target_domain_key,
                answer=answer,
            )
            offer_navigation = mode in {"switch_card", "redirect_domain"} and bool(target_card_key or target_domain_key)

        return OrionSiteDecision(
            mode=mode,  # type: ignore[arg-type]
            card_key=response_card_key,
            target_card_key=target_card_key,
            target_domain_key=target_domain_key,
            offer_navigation=offer_navigation,
            topic=topic,
            answer=answer,
            reason=reason,
            should_change_draft=bool(model_result.output.get("should_change_draft")) if mode == "update_card" else False,
            confidence=confidence,  # type: ignore[arg-type]
            model_status=model_result.status,
            model_input={**model_input, **model_metadata},
        )

    active_card_key = _active_card_key(model_input)
    topic, target_card_key, target_domain_key, answer = _fallback_answer(
        admin_message,
        active_card_key=active_card_key,
        mode="off_topic",
        topic=None,
        target_card_key=None,
        target_domain_key=None,
        answer=None,
    )

    return OrionSiteDecision(
        mode="off_topic",
        card_key=active_card_key,
        target_card_key=target_card_key,
        target_domain_key=target_domain_key,
        topic=topic,
        answer=answer,
        offer_navigation=bool(target_card_key or target_domain_key),
        reason="model_unavailable_card_fallback",
        should_change_draft=False,
        confidence="low",
        model_status=model_result.status,
        model_input=model_input,
    )


# Compatibility alias during site_config normalization.
decide_site_route = decide_site_config_route
