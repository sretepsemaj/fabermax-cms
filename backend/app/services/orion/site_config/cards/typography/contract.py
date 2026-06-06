from __future__ import annotations

from typing import Any


CARD_KEY = "typography"

ALLOWED_FIELDS = [
    "primary_font",
]

ALLOWED_MODES = [
    "update_card",
    "answer_question",
    "save_card",
    "switch_card",
    "redirect_domain",
]

OUT_OF_SCOPE = {
    "site name": "branding",
    "logo": "branding",
    "logo path": "branding",
    "brand font": "branding",
    "site name font": "branding",
    "colors": "theme",
    "theme": "theme",
    "seo": "seo",
    "search": "seo",
    "search description": "seo",
    "buttons": "components",
    "corner radius": "components",
    "layout": "components",
    "starter pages": "site_profile",
    "media roles": "site_profile",
    "collections": "site_profile",
    "contact details": "contact_page",
}


def card_contract_for_model() -> dict[str, Any]:
    return {
        "card_key": CARD_KEY,
        "title": "Typography",
        "purpose": (
            "Choose the main font direction used across the site. This card only controls "
            "the primary site font for general page text."
        ),
        "allowed_fields": ALLOWED_FIELDS,
        "field_help": {
            "primary_font": (
                "The main font used for most site text. The admin can give a broad style "
                "such as clean, modern, classic, readable, serif, or sans-serif, or name a font."
            ),
        },
        "out_of_scope": OUT_OF_SCOPE,
        "allowed_modes": ALLOWED_MODES,
        "rules": [
            "Only classify or extract information for primary_font.",
            "Do not treat site name font, logo, colors, SEO, buttons, starter pages, contact details, or theme style as Typography fields.",
            "If the admin asks about the main font or typography, use answer_question.",
            "If the admin provides or changes the main font direction, use update_card.",
            "If the admin clearly approves the current card draft or asks to save it, use save_card.",
            "If the admin asks to change a field handled by another Site Identity & Theme card, use switch_card and set target_card_key when known.",
            "If the admin asks to change a field handled by another Orion domain, use redirect_domain and set target_domain_key when known.",
        ],
    }


def empty_card_summary() -> dict[str, object | None]:
    return {
        "primary_font": None,
    }


def fallback_decision_answer(
    message: str,
    *,
    mode: str,
    topic: str | None = None,
    target_card_key: str | None = None,
) -> tuple[str | None, str | None, str | None]:
    compact = _compact_message(message)
    resolved_topic = _typography_topic_from_message(compact, topic)

    if "site name" in compact or "brand font" in compact or "logo" in compact:
        return resolved_topic, "branding", (
            "That belongs to the Branding card. Typography only controls the main font used across the site."
        )

    if "color" in compact or "theme" in compact:
        return resolved_topic, "theme", (
            "Colors belong to the Theme card, not Typography. "
            "This card only handles the main site font."
        )

    if "seo" in compact or "search" in compact:
        return resolved_topic, "seo", (
            "Search descriptions belong to a later SEO section, not Typography. "
            "This card only handles the main site font."
        )

    if "button" in compact or "corner" in compact:
        return resolved_topic, "components", (
            "Buttons and corners belong to a later component styling section, not Typography. "
            "This card only handles the main site font."
        )

    if mode == "answer_question":
        return resolved_topic, target_card_key, (
            "Typography controls the main font used for most site text. "
            "You can choose a broad style like clean, modern, classic, or readable, or name a specific font."
        )

    if mode in {"switch_card", "redirect_domain"}:
        return resolved_topic, target_card_key, (
            "That belongs outside Typography. This card only handles the main site font."
        )

    return resolved_topic, target_card_key, None


def _compact_message(value: str) -> str:
    return " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").split())


def _typography_topic_from_message(message: str, topic: str | None = None) -> str | None:
    normalized_topic = _compact_message(topic or "")

    if normalized_topic in {"font", "fonts", "main font", "body font", "primary font", "primary_font", "typography"}:
        return "primary_font"

    if "font" in message or "typography" in message or "typeface" in message:
        return "primary_font"

    return topic
