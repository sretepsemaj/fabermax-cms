from __future__ import annotations

from app.schemas.orion.site_profile import OrionSiteProfileSummary
from app.services.orion.site_profile.summary_state import merge_site_profile_summary


def test_merge_preserves_site_type_fields_when_same_card_follow_up_omits_them() -> None:
    previous = OrionSiteProfileSummary(
        admin_message="im a electrician and have online customers",
        model_status="completed",
        model_input={
            "card_key": "site_type",
            "card_summary": {
                "site_type": "services",
                "business_type": "electrician",
                "primary_work": "electrical services",
                "audience": "online customers",
                "missing_fields": [],
            },
        },
        site_type="services",
        business_type="electrician",
        primary_work="electrical services",
        audience="online customers",
    )

    next_summary = OrionSiteProfileSummary(
        admin_message="actually make the audience homeowners",
        model_status="completed",
        model_input={
            "card_key": "site_type",
            "card_summary": {
                "site_type": "",
                "business_type": "",
                "primary_work": "",
                "audience": "homeowners",
                "missing_fields": [],
            },
        },
        site_type="",
        business_type="",
        primary_work="",
        audience="homeowners",
    )

    merged = merge_site_profile_summary(previous, next_summary)

    assert merged.site_type == "services"
    assert merged.business_type == "electrician"
    assert merged.primary_work == "electrical services"
    assert merged.audience == "homeowners"
