from __future__ import annotations

from typing import Any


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


def safe_choice(value: str, allowed: set[str], fallback: str) -> str:
    return value if value in allowed else fallback


def safe_nullable_choice(value: str | None, allowed: set[str]) -> str | None:
    if value in allowed:
        return value
    return None


def proposal_task_for_card(card_key: str | None) -> str:
    return PROPOSAL_TASK_BY_CARD_KEY.get(card_key or "", PROPOSAL_TASK_BY_CARD_KEY["site_type"])
