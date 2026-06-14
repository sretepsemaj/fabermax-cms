from __future__ import annotations

from typing import Any

"""Site Config decide contract and stable handoff labels.

This module defines the model-facing router schema plus the normalized enums
and helper lookups that downstream code can rely on.
"""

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
            "description": "Short snake_case topic, such as site_name, brand_font, primary_color, card_radius, or seo_description.",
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
VALID_CARD_KEYS = {"branding", "typography", "theme", "components", "seo"}
VALID_DOMAIN_KEYS = {"site_profile", "header_nav", "pages", "media", "footer", "contact_page"}
VALID_CONFIDENCE = {"low", "medium", "high"}

PROPOSAL_TASK_BY_CARD_KEY = {
    "branding": "site_config_branding_summary",
    "typography": "site_config_typography_summary",
    "theme": "site_config_theme_summary",
    "components": "site_config_components_summary",
    "seo": "site_config_seo_summary",
}


def safe_choice(value: str, allowed: set[str], fallback: str) -> str:
    return value if value in allowed else fallback



def safe_nullable_choice(value: str | None, allowed: set[str]) -> str | None:
    if value in allowed:
        return value
    return None



def proposal_task_for_card(card_key: str | None) -> str:
    return PROPOSAL_TASK_BY_CARD_KEY.get(card_key or "", PROPOSAL_TASK_BY_CARD_KEY["branding"])
