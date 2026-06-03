from __future__ import annotations

from typing import Any

from app.services.site_profile._vocabulary import ALLOWED_SITE_PROFILE_ASSET_ROLES


CARD_KEY = "assets"

ALLOWED_FIELDS = [
    "suggested_asset_roles",
    "suggested_collections",
]

ALLOWED_MODES = [
    "update_card",
    "answer_question",
    "save_card",
    "out_of_scope",
]

REQUIRED_FIELDS: list[str] = []

OUT_OF_SCOPE = {
    "site type": "site_type",
    "business type": "site_type",
    "work": "site_type",
    "audience": "site_type",
    "starter pages": "starter_pages",
    "pages": "starter_pages",
    "templates": "starter_pages",
    "site name": "site_config",
    "logo": "site_config",
    "colors": "site_config",
    "fonts": "site_config",
    "theme": "site_config",
    "seo": "site_config",
    "header": "header_nav",
    "footer": "footer",
    "contact details": "contact_page",
}


def card_contract_for_model() -> dict[str, Any]:
    return {
        "card_key": CARD_KEY,
        "title": "Assets",
        "purpose": (
            "Choose how images, files, and reusable content should be organized. "
            "This card controls allowed asset roles and business-specific collections."
        ),
        "allowed_fields": ALLOWED_FIELDS,
        "required_fields": REQUIRED_FIELDS,
        "field_help": {
            "suggested_asset_roles": (
                "Template/block image or file slots chosen from allowed roles, such as hero_image, profile_image, inventory_image, service_image, team_image, and contact_image."
            ),
            "suggested_collections": (
                "Business-specific content or asset groups such as necklaces, bracelets, tagua_nut_jewelry, services, projects, menu_items, or team_members."
            ),
        },
        "allowed_asset_roles": ALLOWED_SITE_PROFILE_ASSET_ROLES,
        "out_of_scope": OUT_OF_SCOPE,
        "allowed_modes": ALLOWED_MODES,
        "rules": [
            "Only classify or extract information for allowed_fields.",
            "Do not treat site type, starter pages, templates, site name, logo, colors, fonts, SEO, header, footer, or contact details as Assets fields.",
            "suggested_asset_roles must use only allowed_asset_roles. Never invent asset role names.",
            "suggested_collections should be concrete business-specific groups, not page names or system labels.",
            "Asset roles describe where an asset is used. Collections describe what the asset/content belongs to.",
            "If the admin lists products, services, project types, materials, menu groups, or work categories, those usually belong in suggested_collections.",
            "If the admin asks about this card or a field, use answer_question.",
            "If the admin provides or changes asset roles or collections, use update_card.",
            "If the admin clearly approves the current card draft or asks to save it, use save_card.",
            "If the admin asks to change a field outside this card, use out_of_scope and set target_card_key when known.",
        ],
    }


def empty_card_summary() -> dict[str, object]:
    return {
        "suggested_asset_roles": [],
        "suggested_collections": [],
    }


def fallback_decision_answer(
    message: str,
    *,
    mode: str,
    topic: str | None = None,
    target_card_key: str | None = None,
) -> tuple[str | None, str | None, str | None]:
    compact = _compact_message(message)
    resolved_topic = _assets_topic_from_message(compact, topic)

    if "page" in compact or "template" in compact:
        return resolved_topic, "starter_pages", (
            "Pages and templates belong to the Starter Pages card. Assets only handles asset roles and collections."
        )

    if any(word in compact for word in ("business", "audience", "what i do", "what they do", "site type")):
        return resolved_topic, "site_type", (
            "That belongs to the Site Type card. Assets only handles asset roles and collections."
        )

    if any(word in compact for word in ("logo", "color", "font", "theme", "seo", "search", "site name")):
        return resolved_topic, "site_config", (
            "That belongs to Site Identity & Theme. Assets only handles asset roles and collections."
        )

    if mode == "answer_question":
        return resolved_topic, target_card_key, (
            "Assets controls reusable image/file roles and business-specific collections. Roles are usage slots; collections are content groups."
        )

    if mode == "out_of_scope":
        return resolved_topic, target_card_key, (
            "That belongs outside Assets. This card only handles asset roles and collections."
        )

    return resolved_topic, target_card_key, None


def _compact_message(value: str) -> str:
    return " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").split())


def _assets_topic_from_message(message: str, topic: str | None = None) -> str | None:
    normalized_topic = _compact_message(topic or "")

    if normalized_topic in {"asset roles", "asset role", "roles", "suggested asset roles"}:
        return "suggested_asset_roles"
    if normalized_topic in {"collections", "collection", "asset collections", "suggested collections"}:
        return "suggested_collections"

    if "role" in message or "slot" in message or "hero image" in message or "profile image" in message:
        return "suggested_asset_roles"
    if "collection" in message or "group" in message or "category" in message or "product" in message or "service" in message:
        return "suggested_collections"

    return topic
