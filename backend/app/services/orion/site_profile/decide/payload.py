from __future__ import annotations

from app.schemas.orion import OrionSiteProfileSummary
from app.services.orion.site_profile.page_context import (
    site_profile_decide_context_for_model,
)
from app.services.orion.text import string_value

from .contract import VALID_CARD_KEYS


def build_site_profile_decision_model_input(
    *,
    admin_message: str,
    current_draft: OrionSiteProfileSummary | None,
    card_key: str | None = None,
    current_card_draft: dict[str, object] | None = None,
) -> dict[str, object]:
    return site_profile_decide_context_for_model(
        admin_message=admin_message,
        card_key=card_key,
        current_draft=current_draft,
        current_card_draft=current_card_draft,
    )


def active_card_key(model_input: dict[str, object]) -> str:
    active_card = model_input.get("active_card")
    if isinstance(active_card, dict):
        card_key = string_value(active_card.get("card_key"))
        if card_key in VALID_CARD_KEYS:
            return card_key
    return "site_type"
