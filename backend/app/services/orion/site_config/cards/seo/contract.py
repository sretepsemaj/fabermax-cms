from __future__ import annotations

from typing import Any


CARD_KEY = "seo"

ALLOWED_FIELDS = [
    "seo_title",
    "seo_description",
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
    "layout": "components",
    "container width": "components",
    "content width": "components",
    "corner radius": "components",
    "buttons": "components",
    "inputs": "components",
    "starter pages": "site_profile",
    "media roles": "site_profile",
    "collections": "site_profile",
    "contact details": "contact_page",
}


def card_contract_for_model() -> dict[str, Any]:
    return {
        "card_key": CARD_KEY,
        "title": "SEO",
        "purpose": (
            "Collect the default search title and search description for the site. "
            "This card only controls global SEO defaults, not per-page SEO."
        ),
        "allowed_fields": ALLOWED_FIELDS,
        "field_help": {
            "seo_title": (
                "The default title search engines and link previews may show. "
                "A good default usually includes the site name and main business type."
            ),
            "seo_description": (
                "The short default search description for the site. It should be a clear, "
                "plain-language sentence about what the site or business offers."
            ),
        },
        "out_of_scope": OUT_OF_SCOPE,
        "allowed_modes": ALLOWED_MODES,
        "rules": [
            "Only classify or extract information for seo_title and seo_description.",
            "Do not extract logo, fonts, colors, layout, starter pages, contact details, or per-page content.",
            "If the admin asks what SEO means or what a search description is, use answer_question.",
            "If the admin provides or changes the SEO title or description, use update_card.",
            "If the admin asks Orion to suggest SEO from known context, use update_card and draft safe defaults.",
            "If the admin clearly approves the current card draft or asks to save it, use save_card.",
            "If the admin asks to change a field handled by another Site Identity & Theme card, use switch_card and set target_card_key when known.",
            "If the admin asks to change a field handled by another Orion domain, use redirect_domain and set target_domain_key when known.",
        ],
    }


def empty_card_summary() -> dict[str, object | None]:
    return {
        "seo_title": None,
        "seo_description": None,
    }


def fallback_decision_answer(
    message: str,
    *,
    mode: str,
    topic: str | None = None,
    target_card_key: str | None = None,
) -> tuple[str | None, str | None, str | None]:
    compact = _compact_message(message)
    resolved_topic = _seo_topic_from_message(compact, topic)

    if "font" in compact or "typography" in compact or "typeface" in compact:
        return resolved_topic, "typography", (
            "Fonts belong to the Typography card. SEO only handles the default search title and search description."
        )

    if "color" in compact or "theme" in compact:
        return resolved_topic, "theme", (
            "Colors belong to the Theme card. SEO only handles the default search title and search description."
        )

    if "logo" in compact or "site name" in compact or "brand" in compact:
        return resolved_topic, "branding", (
            "Site name, logo, and brand-name font belong to the Branding card. SEO only handles search defaults."
        )

    if "button" in compact or "corner" in compact or "radius" in compact or "layout" in compact:
        return resolved_topic, "components", (
            "Layout and corner radius belong to the Components card. SEO only handles search defaults."
        )

    if mode == "answer_question":
        return resolved_topic, target_card_key, (
            "SEO defaults are the fallback search title and description for the whole site. "
            "Individual pages can still have their own SEO later."
        )

    if mode in {"switch_card", "redirect_domain"}:
        return resolved_topic, target_card_key, (
            "That belongs outside SEO. This card only handles the default search title and search description."
        )

    return resolved_topic, target_card_key, None


def _compact_message(value: str) -> str:
    return " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").split())


def _seo_topic_from_message(message: str, topic: str | None = None) -> str | None:
    normalized_topic = _compact_message(topic or "")

    if normalized_topic in {"seo", "seo title", "seo_title", "search title", "title"}:
        return "seo_title"
    if normalized_topic in {"seo description", "seo_description", "search description", "description"}:
        return "seo_description"

    if "description" in message or "snippet" in message or "meta description" in message:
        return "seo_description"
    if "title" in message or "seo" in message or "search" in message:
        return "seo_title"

    return topic
