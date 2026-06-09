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
                "site_type": "services",
                "business_type": "electrician",
                "primary_work": "electrical services",
                "audience": "homeowners",
                "missing_fields": [],
            },
        },
        site_type="services",
        business_type="electrician",
        primary_work="electrical services",
        audience="homeowners",
    )

    merged = merge_site_profile_summary(previous, next_summary)

    assert merged.site_type == "services"
    assert merged.business_type == "electrician"
    assert merged.primary_work == "electrical services"
    assert merged.audience == "homeowners"


def test_merge_preserves_active_card_missing_fields_for_starter_pages() -> None:
    previous = OrionSiteProfileSummary(
        admin_message="home and about",
        model_status="completed",
        model_input={
            "card_key": "starter_pages",
            "card_summary": {
                "suggested_default_pages": ["Home", "About"],
                "suggested_templates": ["home"],
                "missing_fields": ["suggested_templates"],
            },
        },
        suggested_default_pages=["Home", "About"],
        suggested_templates=["home"],
        missing_fields=["suggested_templates"],
    )

    next_summary = OrionSiteProfileSummary(
        admin_message="use home and content templates",
        model_status="completed",
        model_input={
            "card_key": "starter_pages",
            "card_summary": {
                "suggested_default_pages": ["Home", "About"],
                "suggested_templates": ["home", "content"],
                "missing_fields": ["suggested_default_pages"],
            },
        },
        suggested_default_pages=["Home", "About"],
        suggested_templates=["home", "content"],
        missing_fields=["suggested_default_pages"],
    )

    merged = merge_site_profile_summary(previous, next_summary)

    assert merged.suggested_default_pages == ["Home", "About"]
    assert merged.suggested_templates == ["home", "content"]
    assert merged.missing_fields == ["suggested_default_pages"]


def test_merge_allows_clearing_optional_site_type_fields() -> None:
    previous = OrionSiteProfileSummary(
        admin_message="plumber for homeowners",
        model_status="completed",
        model_input={
            "card_key": "site_type",
            "card_summary": {
                "site_type": "services",
                "business_type": "plumber",
                "primary_work": "plumbing services",
                "audience": "homeowners",
                "missing_fields": [],
            },
        },
        site_type="services",
        business_type="plumber",
        primary_work="plumbing services",
        audience="homeowners",
        missing_fields=[],
    )

    next_summary = OrionSiteProfileSummary(
        admin_message="remove the audience",
        model_status="completed",
        model_input={
            "card_key": "site_type",
            "card_summary": {
                "site_type": "services",
                "business_type": "plumber",
                "primary_work": "plumbing services",
                "audience": None,
                "missing_fields": [],
            },
        },
        site_type="services",
        business_type="plumber",
        primary_work="plumbing services",
        audience="",
        missing_fields=[],
    )

    merged = merge_site_profile_summary(previous, next_summary)

    assert merged.audience == ""
    assert merged.missing_fields == []


def test_merge_allows_clearing_starter_page_lists_and_missing_fields() -> None:
    previous = OrionSiteProfileSummary(
        admin_message="home and about",
        model_status="completed",
        model_input={
            "card_key": "starter_pages",
            "card_summary": {
                "suggested_default_pages": ["Home", "About"],
                "suggested_templates": ["home", "content"],
                "missing_fields": ["suggested_templates"],
            },
        },
        suggested_default_pages=["Home", "About"],
        suggested_templates=["home", "content"],
        missing_fields=["suggested_templates"],
    )

    next_summary = OrionSiteProfileSummary(
        admin_message="clear the starter pages and let Orion choose later",
        model_status="completed",
        model_input={
            "card_key": "starter_pages",
            "card_summary": {
                "suggested_default_pages": [],
                "suggested_templates": [],
                "missing_fields": [],
            },
        },
        suggested_default_pages=[],
        suggested_templates=[],
        missing_fields=[],
    )

    merged = merge_site_profile_summary(previous, next_summary)

    assert merged.suggested_default_pages == []
    assert merged.suggested_templates == []
    assert merged.missing_fields == []
