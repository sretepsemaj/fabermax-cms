from __future__ import annotations

from typing import Any


CARD_KEY = "theme"

ALLOWED_FIELDS = [
    "primary_color",
    "accent_color",
    "theme_mode",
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
    "font": "typography",
    "typography": "typography",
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
        "title": "Theme",
        "purpose": (
            "Choose a simple site color theme. This card only collects a main color, "
            "an optional accent color, and whether the theme should be light or dark."
        ),
        "allowed_fields": ALLOWED_FIELDS,
        "field_help": {
            "primary_color": "The main color the admin wants for the site theme.",
            "accent_color": "An optional supporting color. Leave null if the admin does not clearly give one.",
            "theme_mode": "Either light or dark. Use light unless the admin clearly asks for dark.",
        },
        "out_of_scope": OUT_OF_SCOPE,
        "allowed_modes": ALLOWED_MODES,
        "rules": [
            "Only classify or extract information for primary_color, accent_color, and theme_mode.",
            "Do not extract fonts, logo, site name, SEO, buttons, corner radius, layout, starter pages, or contact details.",
            "If the admin asks what this card does, use answer_question.",
            "If the admin provides a color theme preference, use update_card.",
            "If the admin clearly approves the current card draft or asks to save it, use save_card.",
            "If the admin asks for exact per-field color control, explain that Orion can create a balanced suggestion and the admin can adjust fields before saving.",
            "If the admin asks to change a field handled by another Site Identity & Theme card, use switch_card and set target_card_key when known.",
            "If the admin asks to change a field handled by another Orion domain, use redirect_domain and set target_domain_key when known.",
        ],
    }


def empty_card_summary() -> dict[str, object | None]:
    return {
        "primary_color": None,
        "accent_color": None,
        "theme_mode": None,
    }


def fallback_decision_answer(
    message: str,
    *,
    mode: str,
    topic: str | None = None,
    target_card_key: str | None = None,
) -> tuple[str | None, str | None, str | None]:
    compact = _compact_message(message)
    resolved_topic = _theme_topic_from_message(compact, topic)

    if "font" in compact or "typography" in compact or "typeface" in compact:
        return resolved_topic, "typography", (
            "Fonts belong to the Typography card. Theme only handles the main color, optional accent color, and light or dark mode."
        )

    if "button" in compact or "corner" in compact or "radius" in compact or "layout" in compact:
        return resolved_topic, "components", (
            "Buttons, layout, and corner style belong to a later Components section. "
            "Theme only handles the site color theme."
        )

    if "seo" in compact or "search" in compact:
        return resolved_topic, "seo", (
            "Search descriptions belong to a later SEO section. Theme only handles the site color theme."
        )

    if mode == "answer_question":
        return resolved_topic, target_card_key, (
            "Theme controls the main colors for the website, including page background, text, borders, and button colors. "
            "Give one main color, an optional accent color, and whether you prefer a light or dark theme."
        )

    if mode in {"switch_card", "redirect_domain"}:
        return resolved_topic, target_card_key, (
            "That belongs outside Theme. This card only handles the main color, optional accent color, and light or dark mode."
        )

    return resolved_topic, target_card_key, None


def _compact_message(value: str) -> str:
    return " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").split())


def _theme_topic_from_message(message: str, topic: str | None = None) -> str | None:
    normalized_topic = _compact_message(topic or "")

    if normalized_topic in {"primary color", "primary_color", "main color", "color", "colors"}:
        return "primary_color"
    if normalized_topic in {"accent color", "accent_color", "accent"}:
        return "accent_color"
    if normalized_topic in {"theme mode", "theme_mode", "mode", "light", "dark"}:
        return "theme_mode"

    if "accent" in message:
        return "accent_color"
    if "dark" in message or "light" in message:
        return "theme_mode"
    if "color" in message or "theme" in message:
        return "primary_color"

    return topic
