from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteContext


CARD_SUMMARY_SHAPES: dict[str, dict[str, str]] = {
    "branding": {
        "site_name": "string|null",
        "logo_path": "string|null",
        "site_name_font": "string|null",
    },
    "typography": {
        "primary_font": "string|null",
    },
    "theme": {
        "primary_color": "string|null",
        "accent_color": "string|null",
        "theme_mode": "light|dark|null",
    },
    "components": {
        "container_width": "string|null",
        "content_width": "string|null",
        "card_radius": "string|null",
        "button_radius": "string|null",
        "input_radius": "string|null",
    },
    "seo": {
        "seo_title": "string|null",
        "seo_description": "string|null",
    },
}

SITE_CONFIG_SUMMARY_SHAPE: dict[str, object] = {
    "card_key": "branding|typography|theme|components|seo",
    "card_summary": CARD_SUMMARY_SHAPES,
    "missing_fields": "active card field names only",
}

SITE_CONFIG_SAVE_SHAPE: dict[str, object] = {
    "identity": {
        "site_name": "string",
        "logo_path": "string|null",
        "logo_alt_text": "string|null",
    },
    "brand": {
        "site_name_font": "string|null",
    },
    "theme": {
        "primary_font": "string|null",
        "colors": {
            "bg": "hex color",
            "panel": "hex color",
            "text": "hex color",
            "text_muted": "hex color",
            "border": "hex color",
            "border_soft": "hex color",
            "button_bg": "hex color",
            "button_bg_hover": "hex color",
            "button_text": "hex color",
            "button_text_hover": "hex color",
        },
        "layout": {
            "container_width": "CSS size|null",
            "content_width": "CSS size|null",
        },
        "radius": {
            "card": "CSS size|null",
            "button": "CSS size|null",
            "input": "CSS size|null",
        },
    },
    "seo_defaults": {
        "title": "string|null",
        "description": "string|null",
    },
}

CARD_SEQUENCE_REQUIRED_FIELDS: dict[str, list[str]] = {
    "branding": ["site_name"],
    "typography": [],
    "theme": [],
    "components": [],
    "seo": [],
}


def _controls_from_contract(contract: dict[str, Any]) -> list[str]:
    controls: list[str] = []
    for field in contract.get("allowed_fields", []):
        label = str(field or "").replace("_", " ").strip()
        if label:
            controls.append(label)
    return controls


def _cards_for_page_context() -> list[dict[str, object]]:
    from app.services.orion.site_config.cards import get_site_card_contracts

    cards: list[dict[str, object]] = []
    for index, contract in enumerate(get_site_card_contracts()):
        cards.append(
            {
                "card_key": contract.get("card_key", ""),
                "title": contract.get("title", ""),
                "order": index + 1,
                "purpose": contract.get("purpose", ""),
                "controls": _controls_from_contract(contract),
                "required_fields": CARD_SEQUENCE_REQUIRED_FIELDS.get(str(contract.get("card_key", "")), []),
            }
        )
    return cards


def _field_catalog_for_page_context() -> dict[str, Any]:
    from app.services.orion.site_config.cards import get_site_card_contracts

    catalog: dict[str, Any] = {}
    for contract in get_site_card_contracts():
        card_key = str(contract.get("card_key", ""))
        field_help = contract.get("field_help")
        if not isinstance(field_help, dict):
            field_help = {}
        for field in contract.get("allowed_fields", []):
            field_key = str(field or "")
            if not field_key:
                continue
            catalog[field_key] = {
                "card_key": card_key,
                "label": field_key.replace("_", " ").title(),
                "description": str(field_help.get(field_key, "")),
            }
    return catalog


def site_config_page_context_for_model() -> dict[str, Any]:
    return {
        "page_key": "site_identity_theme",
        "step": "site_config",
        "title": "Site Identity & Theme",
        "purpose": (
            "Configure global site identity and visual defaults one card at a time. "
            "The cards collect Branding, Typography, Theme, Components, and SEO."
        ),
        "cards": _cards_for_page_context(),
        "rules": [
            "Answer page-level questions using this page_context.",
            "For field changes, only the active_card may update data.",
            "Only offer switches to cards listed in cards.",
            "If the admin asks about another card, name the owning card and keep the active card unchanged unless the UI switches cards.",
        ],
    }


def get_page_context() -> OrionSiteContext:
    return OrionSiteContext(
        task="site_config_setup",
        goal=(
            "Prepare global site identity, branding, typography, theme, component styling, "
            "and SEO defaults from the admin message one card at a time."
        ),
        summary_shape=SITE_CONFIG_SUMMARY_SHAPE,
        proposal_shape=SITE_CONFIG_SAVE_SHAPE,
        field_catalog=_field_catalog_for_page_context(),
        required_summary_fields=[],
        model_instruction=(
            "Use the active_card contract as the source of truth. Return or reason about "
            "only the active card's fields. Keep JSON keys and card keys in English. "
            "Use the admin's language only for human-visible content such as site_name, "
            "seo_title, and seo_description. Put only active-card field names in "
            "missing_fields, and do not guess required fields unless the admin asks Orion to choose."
        ),
    )
