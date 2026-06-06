from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteProposal, OrionSiteSummary
from app.services.orion.site_config.cards import summarize_site_config_card
from app.services.orion.site_config.page_context import get_site_config_context
from app.services.orion.site_config.proposal import propose_site_config_from_summary
from app.services.orion.site_config.summary_state import merge_site_config_summary


def propose_site_config_post(
    *,
    admin_message: str,
    current_summary: OrionSiteSummary | dict[str, object] | None = None,
    card_key: str | None = None,
    current_card_draft: dict[str, object] | None = None,
) -> tuple[OrionSiteSummary, OrionSiteProposal]:
    context = get_site_config_context()
    card_summary = summarize_site_config_card(
        card_key or "branding",
        admin_message=admin_message,
        current_card_draft=current_card_draft,
        context=context,
    )
    merged_summary = merge_site_config_summary(current_summary, card_summary)
    merged_summary.context = context
    proposal = propose_site_config_from_summary(
        merged_summary,
        active_card_key=card_key or "branding",
        card_summary=_card_summary_data(card_summary),
    )
    return merged_summary, proposal


def _card_summary_data(card_summary: OrionSiteSummary) -> dict[str, Any]:
    model_input = card_summary.model_input
    if isinstance(model_input, dict):
        data = model_input.get("card_summary")
        if isinstance(data, dict):
            return data
    return {}
