from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteProfileProposal, OrionSiteProfileSummary
from app.services.orion.site_profile.cards import summarize_site_profile_card
from app.services.orion.site_profile.page_context import get_site_profile_context
from app.services.orion.site_profile.proposal import propose_site_profile_from_summary
from app.services.orion.site_profile._utils import string_list, string_value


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
    merged_summary = _merge_site_profile_summary(current_summary, card_summary)
    merged_summary.context = context
    proposal = propose_site_profile_from_summary(merged_summary)
    return merged_summary, proposal


def _summary_dict(value: OrionSiteProfileSummary | dict[str, object] | None) -> dict[str, object]:
    if value is None:
        return {}
    if hasattr(value, "model_dump"):
        dumped = value.model_dump()
        return dumped if isinstance(dumped, dict) else {}
    return value if isinstance(value, dict) else {}


def _missing_fields_for(summary: OrionSiteProfileSummary) -> list[str]:
    missing: list[str] = []
    if not summary.site_type:
        missing.append("site type")
    if not summary.work:
        missing.append("work")
    if not summary.audience:
        missing.append("audience")
    if not summary.business_type:
        missing.append("business type")
    return missing


def _merge_site_profile_summary(
    previous: OrionSiteProfileSummary | dict[str, object] | None,
    next_summary: OrionSiteProfileSummary,
) -> OrionSiteProfileSummary:
    previous_summary = _summary_dict(previous)
    next_data = next_summary.model_dump()

    merged = OrionSiteProfileSummary(
        admin_message=next_summary.admin_message,
        context=next_summary.context,
        model_status=next_summary.model_status,
        model_input=next_summary.model_input,
        suggested_profile_key=string_value(next_data.get("suggested_profile_key"))
        or string_value(previous_summary.get("suggested_profile_key")),
        site_type=string_value(next_data.get("site_type")) or string_value(previous_summary.get("site_type")),
        business_type=string_value(next_data.get("business_type"))
        or string_value(previous_summary.get("business_type")),
        work=string_value(next_data.get("work")) or string_value(previous_summary.get("work")),
        audience=string_value(next_data.get("audience")) or string_value(previous_summary.get("audience")),
        tone=string_list(next_data.get("tone")) or string_list(previous_summary.get("tone")),
        suggested_templates=string_list(next_data.get("suggested_templates"))
        or string_list(previous_summary.get("suggested_templates")),
        suggested_default_pages=string_list(next_data.get("suggested_default_pages"))
        or string_list(previous_summary.get("suggested_default_pages")),
        suggested_media_roles=string_list(next_data.get("suggested_media_roles"))
        or string_list(previous_summary.get("suggested_media_roles")),
        suggested_collections=string_list(next_data.get("suggested_collections"))
        or string_list(previous_summary.get("suggested_collections")),
        deferred_to_site_config=string_list(next_data.get("deferred_to_site_config"))
        or string_list(previous_summary.get("deferred_to_site_config")),
        missing_fields=[],
    )
    merged.missing_fields = _missing_fields_for(merged)
    return merged
