from __future__ import annotations

from typing import Any


CARD_KEY = "typography"

ALLOWED_FIELDS = [
    "primary_font",
    "brand_font",
    "nav_font",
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
            "Choose the shared font direction used across the site. This card controls "
            "the primary site font, optional special brand font, and optional nav font."
        ),
        "allowed_fields": ALLOWED_FIELDS,
        "field_help": {
            "primary_font": (
                "The main font used for most site text. The admin can give a broad style "
                "such as clean, modern, classic, readable, serif, or sans-serif, or name a font."
            ),
            "brand_font": (
                "Optional special font for the displayed site name or brand wordmark. "
                "If blank, it inherits the primary font."
            ),
            "nav_font": (
                "Optional font for nav items. If blank, it inherits the primary font."
            ),
        },
        "out_of_scope": OUT_OF_SCOPE,
        "allowed_modes": ALLOWED_MODES,
        "rules": [
            "Only classify or extract information for primary_font, brand_font, and nav_font.",
            "Do not treat site name, logo, colors, SEO, buttons, starter pages, contact details, or theme style as Typography fields.",
            "If the admin asks about fonts or typography, use answer_question.",
            "If the admin provides or changes any of the allowed font fields, use update_card.",
            "If the admin clearly approves the current card draft or asks to save it, use save_card.",
            "If the admin asks to change a field handled by another Site Identity & Theme card, use switch_card and set target_card_key when known.",
            "If the admin asks to change a field handled by another Orion domain, use redirect_domain and set target_domain_key when known.",
        ],
    }


def empty_card_summary() -> dict[str, object | None]:
    return {
        "primary_font": None,
        "brand_font": None,
        "nav_font": None,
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

    if "logo" in compact:
        return resolved_topic, "branding", (
            "Logo details belong to the Branding card. Typography controls the main font plus optional brand and nav fonts."
        )

    if "color" in compact or "theme" in compact:
        return resolved_topic, "theme", (
            "Colors belong to the Theme card, not Typography. "
            "This card only handles the main site font plus optional brand and nav fonts."
        )

    if "seo" in compact or "search" in compact:
        return resolved_topic, "seo", (
            "Search descriptions belong to a later SEO section, not Typography. "
            "This card only handles the main site font plus optional brand and nav fonts."
        )

    if "button" in compact or "corner" in compact:
        return resolved_topic, "components", (
            "Buttons and corners belong to a later component styling section, not Typography. "
            "This card only handles the main site font plus optional brand and nav fonts."
        )

    if mode == "answer_question":
        return resolved_topic, target_card_key, (
            "Typography controls the main font used for most site text, plus optional brand and nav fonts. "
            "Any font left blank can inherit the primary font."
        )

    if mode in {"switch_card", "redirect_domain"}:
        return resolved_topic, target_card_key, (
            "That belongs outside Typography. This card only handles the main site font plus optional brand and nav fonts."
        )

    return resolved_topic, target_card_key, None


def _compact_message(value: str) -> str:
    return " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").split())


def _typography_topic_from_message(message: str, topic: str | None = None) -> str | None:
    normalized_topic = _compact_message(topic or "")

    if normalized_topic in {"font", "fonts", "main font", "body font", "primary font", "primary_font", "typography"}:
        return "primary_font"
    if normalized_topic in {"brand font", "site name font", "site_name_font", "brand_font"}:
        return "brand_font"
    if normalized_topic in {"nav font", "navigation font", "menu font", "nav_font"}:
        return "nav_font"

    if "nav font" in message or "menu font" in message or "navigation font" in message:
        return "nav_font"
    if "brand font" in message or "site name font" in message:
        return "brand_font"
    if "font" in message or "typography" in message or "typeface" in message:
        return "primary_font"

    return topic
