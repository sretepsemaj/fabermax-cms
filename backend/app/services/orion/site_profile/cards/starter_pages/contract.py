from __future__ import annotations

from typing import Any


CARD_KEY = "starter_pages"

ALLOWED_FIELDS = [
    "suggested_default_pages",
    "suggested_templates",
]

ALLOWED_MODES = [
    "update_card",
    "answer_question",
    "save_card",
    "switch_card",
    "redirect_domain",
    "off_topic",
]

REQUIRED_FIELDS: list[str] = []

OUT_OF_SCOPE = {
    "site type": "site_type",
    "business type": "site_type",
    "work": "site_type",
    "audience": "site_type",
    "media roles": "media",
    "media collections": "media",
    "collections": "media",
    "media": "media",
    "site name": "site_config",
    "logo": "site_config",
    "colors": "site_config",
    "fonts": "site_config",
    "theme": "site_config",
    "seo": "site_config",
    "header": "header_nav",
    "footer": "footer",
    "contact details": "footer",
}


def card_contract_for_model() -> dict[str, Any]:
    return {
        "card_key": CARD_KEY,
        "title": "Starter Pages",
        "purpose": (
            "Choose the starter page structure and template types for the site. "
            "This card controls initial pages and which page templates should be enabled."
        ),
        "allowed_fields": ALLOWED_FIELDS,
        "required_fields": REQUIRED_FIELDS,
        "field_help": {
            "suggested_default_pages": "Human-visible starter pages such as Home, Gallery, About, Services, Menu, Projects, or Contact.",
            "suggested_templates": "Enabled template types chosen from home, content, images, and contact.",
        },
        "out_of_scope": OUT_OF_SCOPE,
        "allowed_modes": ALLOWED_MODES,
        "rules": [
            "Only classify or extract information for allowed_fields.",
            "Do not treat business type, audience, media roles, collections, site name, logo, colors, fonts, SEO, header, footer, or contact details as Starter Pages fields.",
            "Use human page titles for suggested_default_pages, not template names.",
            "Use only template values home, content, images, and contact for suggested_templates.",
            "If the admin asks for a gallery, portfolio, products, projects, menu photos, or visual work, include images.",
            "If the admin needs ways to reach the business, include Contact and the contact template.",
            "If the admin asks about this card or a field, use answer_question.",
            "If the admin provides or changes pages or templates, use update_card.",
            "If the admin clearly approves the current card draft or asks to save it, use save_card.",
            "If the admin asks to work on another Site Profile card, use switch_card and set target_card_key.",
            "If the admin asks about another CMS domain, use redirect_domain and set target_domain_key.",
            "If the admin asks for something outside the CMS setup assistant, use off_topic.",
        ],
    }


def empty_card_summary() -> dict[str, object]:
    return {
        "suggested_default_pages": [],
        "suggested_templates": [],
    }


def fallback_decision_answer(
    message: str,
    *,
    mode: str,
    topic: str | None = None,
    target_card_key: str | None = None,
) -> tuple[str | None, str | None, str | None]:
    compact = _compact_message(message)
    resolved_topic = _starter_pages_topic_from_message(compact, topic)

    if "media" in compact or "collection" in compact or "image role" in compact:
        return resolved_topic, "media", (
            "Media roles and collections belong to the Media card. Starter Pages only handles the initial page list and templates."
        )

    if any(word in compact for word in ("business", "audience", "what i do", "what they do", "site type")):
        return resolved_topic, "site_type", (
            "That belongs to the Site Type card. Starter Pages only handles the initial page list and templates."
        )

    if any(word in compact for word in ("logo", "color", "font", "theme", "seo", "search", "site name")):
        return resolved_topic, "site_config", (
            "That belongs to Site Identity & Theme. Starter Pages only handles the initial page list and templates."
        )

    if mode == "answer_question":
        return resolved_topic, target_card_key, (
            "Starter Pages chooses the first pages and template types the site should begin with, such as Home, Gallery, About, and Contact."
        )

    if mode in {"redirect_domain", "off_topic"}:
        return resolved_topic, target_card_key, (
            "That belongs outside Starter Pages. This card only handles the initial page list and enabled templates."
        )

    return resolved_topic, target_card_key, None


def _compact_message(value: str) -> str:
    return " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").split())


def _starter_pages_topic_from_message(message: str, topic: str | None = None) -> str | None:
    normalized_topic = _compact_message(topic or "")

    if normalized_topic in {"pages", "starter pages", "default pages", "suggested default pages"}:
        return "suggested_default_pages"
    if normalized_topic in {"templates", "starter templates", "enabled templates", "suggested templates"}:
        return "suggested_templates"

    if "template" in message:
        return "suggested_templates"
    if "page" in message or "home" in message or "gallery" in message or "about" in message or "contact" in message:
        return "suggested_default_pages"

    return topic
