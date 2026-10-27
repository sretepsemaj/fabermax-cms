from __future__ import annotations

from app.schemas.orion import OrionSiteSummary
from app.services.orion.site_config.page_context import (
    site_config_decide_context_for_model,
)
from app.services.orion.text import string_value

from .contract import VALID_CARD_KEYS

"""Build the broad Site Config router payload.

`decide` gets page and card context so it can route accurately. Proposal should
stay much narrower than this payload.
"""

def build_site_config_decision_model_input(
    *,
    admin_message: str,
    current_draft: OrionSiteSummary | None,
    card_key: str | None = None,
    current_card_draft: dict[str, object] | None = None,
    saved_card_values: dict[str, object] | None = None,
) -> dict[str, object]:
    return site_config_decide_context_for_model(
        admin_message=admin_message,
        card_key=card_key,
        current_draft=current_draft,
        current_card_draft=current_card_draft,
        saved_card_values=saved_card_values,
    )


def active_card_key(model_input: dict[str, object]) -> str:
    active_card = model_input.get("active_card")
    if isinstance(active_card, dict):
        card_key = string_value(active_card.get("card_key"))
        if card_key in VALID_CARD_KEYS:
            return card_key
    return "branding"
