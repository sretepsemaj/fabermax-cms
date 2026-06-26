from __future__ import annotations

from typing import Any


CARD_KEY = "site_type"

ALLOWED_FIELDS = [
    "site_type",
    "starter_category_key",
    "business_type",
    "primary_work",
    "audience",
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

REQUIRED_FIELDS = [
    "primary_work",
]

OUT_OF_SCOPE = {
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
        "title": "Site Profile Type",
        "purpose": (
            "Understand what kind of site we are building, what the person or business does, "
            "and which normalized starter setup category best fits as the initial site structure. "
            "This card also previews the initial starter pages and templates that the setup should launch with. "
            "It collects structural setup context, not branding or visual style."
        ),
        "allowed_fields": ALLOWED_FIELDS,
        "required_fields": REQUIRED_FIELDS,
        "field_help": {
            "site_type": "The broad website type, such as portfolio, gallery, services, restaurant, shop, or brochure site.",
            "starter_category_key": "The normalized starter setup category Orion should use as the initial page and navigation starting point.",
            "business_type": "The kind of person, business, organization, or project the site represents.",
            "primary_work": "What the person or business actually does, makes, offers, sells, or shows.",
            "audience": "Who the site is mainly for. This is useful later for page wording and SEO, but can be left blank.",
            "suggested_default_pages": "The initial starter pages this site profile type should launch with. These are derived from the starter setup and previewed here.",
            "suggested_templates": "The initial starter page templates implied by the starter setup. These are derived from the starter pages preview.",
        },
        "out_of_scope": OUT_OF_SCOPE,
        "allowed_modes": ALLOWED_MODES,
        "rules": [
            "Only classify or extract information for allowed_fields.",
            "Do not treat site name, logo, colors, fonts, SEO, header, footer, or contact details as Site Type fields.",
            "primary_work is the most important field. If the admin says what they do or make, extract it.",
            "site_type and business_type may be inferred safely from primary_work when the admin gives enough context.",
            "Use starter_category_key for the best normalized starter setup fit. This is only the initial page and navigation structure, not a permanent limitation.",
            "suggested_default_pages and suggested_templates are derived preview fields for this card. They should follow the chosen setup and explain the initial launch structure.",
            "audience is helpful but optional. Do not mark it missing unless the admin clearly wants audience-specific setup.",
            "If the admin asks about this card or a field, use answer_question.",
            "If the admin provides or changes an allowed field, use update_card.",
            "If the admin clearly approves the current card draft or asks to save it, use save_card.",
            "If the admin asks to work on another Site Profile card, use switch_card and set target_card_key.",
            "If the admin asks about another CMS domain, use redirect_domain and set target_domain_key.",
            "If the admin asks for something outside the CMS setup assistant, use off_topic.",
        ],
    }


def empty_card_summary() -> dict[str, object | None]:
    return {
        "site_type": None,
        "starter_category_key": None,
        "business_type": None,
        "primary_work": None,
        "audience": None,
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
    resolved_topic = _site_type_topic_from_message(compact, topic)

    if "page" in compact or "template" in compact:
        return resolved_topic, target_card_key, (
            "Starter pages and templates are previewed from the Site Profile Type setup here. The full page list can still change later in Pages."
        )

    if "media" in compact or "collection" in compact or "image" in compact:
        return resolved_topic, target_card_key, (
            "Image choices, media organization, and content grouping happen later in page and media editing. Site Type only handles what kind of site this is and what the business does."
        )

    if any(word in compact for word in ("logo", "color", "font", "theme", "seo", "search", "site name")):
        return resolved_topic, "site_config", (
            "That belongs to Site Identity & Theme. Site Profile only handles the site structure and launch navigation starter pages."
        )

    if mode == "answer_question":
        return resolved_topic, target_card_key, (
            "Site Profile Type captures what kind of website this is, what the business or project does, who the audience is if useful, which starter setup fits best, and the initial starter pages it implies."
        )

    if mode in {"redirect_domain", "off_topic"}:
        return resolved_topic, target_card_key, (
            "That belongs outside Site Profile Type. This card only handles the site type, starter setup category, business type, primary work, optional audience, and the derived starter page preview."
        )

    return resolved_topic, target_card_key, None


def _compact_message(value: str) -> str:
    return " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").split())


def _site_type_topic_from_message(message: str, topic: str | None = None) -> str | None:
    normalized_topic = _compact_message(topic or "")

    if normalized_topic in {"site type", "site_type", "website type", "kind of site"}:
        return "site_type"
    if normalized_topic in {"starter category", "starter setup", "starter_category_key", "category"}:
        return "starter_category_key"
    if normalized_topic in {"starter pages", "default pages", "pages"}:
        return "suggested_default_pages"
    if normalized_topic in {"starter templates", "enabled templates", "templates"}:
        return "suggested_templates"
    if normalized_topic in {"business type", "business_type", "project type"}:
        return "business_type"
    if normalized_topic in {"work", "primary work", "primary_work", "what they do", "what i do"}:
        return "primary_work"
    if normalized_topic in {"audience", "customers", "clients", "visitors"}:
        return "audience"

    if "starter" in message and "category" in message:
        return "starter_category_key"
    if "template" in message:
        return "suggested_templates"
    if "page" in message or "home" in message or "gallery" in message or "about" in message or "contact" in message:
        return "suggested_default_pages"
    if "audience" in message or "customers" in message or "clients" in message or "visitors" in message:
        return "audience"
    if "business" in message or "artist" in message or "gallery" in message or "service" in message:
        return "business_type"
    if "site" in message or "website" in message:
        return "site_type"
    if message:
        return "primary_work"

    return topic
