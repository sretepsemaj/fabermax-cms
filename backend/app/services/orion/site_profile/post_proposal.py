from __future__ import annotations


from app.schemas.orion import OrionSiteProfileProposal, OrionSiteProfileSummary
from app.services.orion.site_profile.cards import summarize_site_profile_card
from app.services.orion.site_profile.page_context import get_site_profile_context
from app.services.orion.site_profile.proposal import propose_site_profile_from_summary
from app.services.orion.site_profile.summary_state import merge_site_profile_summary


def propose_site_profile_post(
    *,
    admin_message: str,
    current_summary: OrionSiteProfileSummary | dict[str, object] | None = None,
    card_key: str | None = None,
    current_card_draft: dict[str, object] | None = None,
) -> tuple[OrionSiteProfileSummary, OrionSiteProfileProposal]:
    context = get_site_profile_context()
    card_summary = summarize_site_profile_card(
        card_key or "site_type",
        admin_message=admin_message,
        current_card_draft=current_card_draft,
        context=context,
    )
    merged_summary = merge_site_profile_summary(current_summary, card_summary)
    merged_summary.context = context
    proposal = propose_site_profile_from_summary(merged_summary)
    return merged_summary, proposal
