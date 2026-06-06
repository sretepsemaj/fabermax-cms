from __future__ import annotations

from typing import Any


CARD_KEY = "components"

ALLOWED_FIELDS = [
    "container_width",
    "content_width",
    "card_radius",
    "button_radius",
    "input_radius",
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
    "colors": "theme",
    "theme": "theme",
    "seo": "seo",
    "search": "seo",
    "starter pages": "site_profile",
    "media roles": "site_profile",
    "collections": "site_profile",
    "contact details": "contact_page",
}


def card_contract_for_model() -> dict[str, Any]:
    return {
        "card_key": CARD_KEY,
        "title": "Components",
        "purpose": (
            "Choose shared component sizing and corner radius. This card controls "
            "layout width plus card, button, and input corner radius."
        ),
        "allowed_fields": ALLOWED_FIELDS,
        "field_help": {
            "container_width": "The maximum width for main page sections, such as 1120px.",
            "content_width": "The maximum width for reading/content areas, such as 720px.",
            "card_radius": "Corner radius for cards or panels, such as 0px, 8px, or 16px.",
            "button_radius": "Corner radius for buttons, such as 0px, 8px, or 999px.",
            "input_radius": "Corner radius for form fields, such as 0px, 6px, or 12px.",
        },
        "out_of_scope": OUT_OF_SCOPE,
        "allowed_modes": ALLOWED_MODES,
        "rules": [
            "Only classify or extract information for allowed_fields.",
            "Do not treat colors, fonts, logo, site name, SEO, starter pages, or contact details as Components fields.",
            "If the admin gives a broad corner style such as sharp, soft, rounded, or pill, map it to practical radius values.",
            "If the admin asks about component sizing or corner radius, use answer_question.",
            "If the admin provides or changes one of the allowed fields, use update_card.",
            "If the admin clearly approves the current card draft or asks to save it, use save_card.",
            "If the admin asks to change a field handled by another Site Identity & Theme card, use switch_card and set target_card_key when known.",
            "If the admin asks to change a field handled by another Orion domain, use redirect_domain and set target_domain_key when known.",
        ],
    }


def empty_card_summary() -> dict[str, object | None]:
    return {
        "container_width": None,
        "content_width": None,
        "card_radius": None,
        "button_radius": None,
        "input_radius": None,
    }


def fallback_decision_answer(
    message: str,
    *,
    mode: str,
    topic: str | None = None,
    target_card_key: str | None = None,
) -> tuple[str | None, str | None, str | None]:
    compact = _compact_message(message)
    resolved_topic = _components_topic_from_message(compact, topic)

    if "color" in compact or "theme" in compact:
        return resolved_topic, "theme", (
            "Colors belong to the Theme card. Components only handles layout width and corner radius."
        )

    if "font" in compact or "typography" in compact or "typeface" in compact:
        return resolved_topic, "typography", (
            "Fonts belong to the Typography card. Components only handles layout width and corner radius."
        )

    if "site name" in compact or "logo" in compact or "brand" in compact:
        return resolved_topic, "branding", (
            "Site name, logo, and brand-name font belong to the Branding card. Components only handles layout width and corner radius."
        )

    if "seo" in compact or "search" in compact:
        return resolved_topic, "seo", (
            "SEO belongs to the SEO card. Components only handles layout width and corner radius."
        )

    if mode == "answer_question":
        return resolved_topic, target_card_key, (
            "Components controls shared layout and corner styling: section width, content width, card corners, button corners, and input corners."
        )

    if mode in {"switch_card", "redirect_domain"}:
        return resolved_topic, target_card_key, (
            "That belongs outside Components. This card only handles layout width and corner radius."
        )

    return resolved_topic, target_card_key, None


def _compact_message(value: str) -> str:
    return " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").split())


def _components_topic_from_message(message: str, topic: str | None = None) -> str | None:
    normalized_topic = _compact_message(topic or "")

    if normalized_topic in {"container width", "container_width", "section width", "page width"}:
        return "container_width"
    if normalized_topic in {"content width", "content_width", "reading width", "text width"}:
        return "content_width"
    if normalized_topic in {"card radius", "card_radius", "card corners", "panel radius"}:
        return "card_radius"
    if normalized_topic in {"button radius", "button_radius", "button corners", "pill buttons"}:
        return "button_radius"
    if normalized_topic in {"input radius", "input_radius", "field radius", "form corners"}:
        return "input_radius"

    if "container" in message or "section width" in message or "page width" in message:
        return "container_width"
    if "content width" in message or "reading width" in message or "text width" in message:
        return "content_width"
    if "card" in message or "panel" in message:
        return "card_radius"
    if "button" in message or "pill" in message:
        return "button_radius"
    if "input" in message or "form" in message or "field" in message:
        return "input_radius"
    if "corner" in message or "radius" in message or "rounded" in message or "sharp" in message:
        return "card_radius"

    return topic
