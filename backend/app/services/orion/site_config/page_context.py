from __future__ import annotations

from typing import Any


def _card_status(index: int) -> str:
    if index == 0:
        return "active_or_previous"
    if index == 1:
        return "next"
    return "later"


def _controls_from_contract(contract: dict[str, Any]) -> list[str]:
    field_help = contract.get("field_help")
    if not isinstance(field_help, dict):
        return [str(field) for field in contract.get("allowed_fields", []) if field]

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
                "status": _card_status(index),
                "purpose": contract.get("purpose", ""),
                "controls": _controls_from_contract(contract),
            }
        )
    return cards


def site_settings_page_context_for_model() -> dict[str, Any]:
    return {
        "page_key": "site_identity_theme",
        "step": "site_settings",
        "title": "Site Identity & Theme",
        "purpose": (
            "Configure the site identity and theme. This page is handled one card at a time "
            "so the admin can make safe, focused choices."
        ),
        "cards": _cards_for_page_context(),
        "future_cards": [
            {
                "card_key": "components",
                "title": "Components",
                "status": "future",
                "controls": [
                    "button style",
                    "corner radius",
                    "layout width",
                ],
            },
            {
                "card_key": "seo",
                "title": "SEO",
                "status": "future",
                "controls": [
                    "SEO title",
                    "search description",
                ],
            },
        ],
        "rules": [
            "Answer page-level questions using this page_context.",
            "For field changes, only the active_card may update data.",
            "Only offer switches to cards listed in cards, not future_cards.",
            "If the admin asks about a later card, explain where it belongs and keep the active card unchanged.",
        ],
    }
