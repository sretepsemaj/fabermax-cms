from __future__ import annotations

from app.schemas.orion.site_profile import OrionSiteProfileSummary
from app.services.orion.site_profile.cards.site_type.summary import _missing_fields
from app.services.orion.site_profile.setup.propose import (
    propose_site_profile_from_summary,
)


def test_gallery_business_type_does_not_duplicate_gallery_in_profile_key_or_label() -> None:
    summary = OrionSiteProfileSummary(
        admin_message="im a art Gallery and I have customers online",
        model_status="completed",
        site_type="gallery",
        business_type="art gallery",
        primary_work="showcases and exhibits artwork online",
        audience="customers online",
        suggested_default_pages=["Home", "Gallery", "About", "Contact"],
        suggested_templates=["home", "media", "content", "contact"],
    )

    proposal = propose_site_profile_from_summary(summary)

    assert proposal.profile_key == "art_gallery"
    assert proposal.label == "Art Gallery"


def test_sparse_summary_uses_neutral_step_01_defaults() -> None:
    summary = OrionSiteProfileSummary(
        primary_work="",
        site_type="",
        business_type="",
        audience="",
        suggested_default_pages=[],
        suggested_templates=[],
    )

    proposal = propose_site_profile_from_summary(summary)

    assert proposal.profile_key == "general_website"
    assert proposal.label == "General Website"
    assert [page.title for page in proposal.default_pages] == ["Home", "About", "Contact"]


def test_site_type_missing_fields_drops_primary_work_when_value_is_present() -> None:
    assert _missing_fields(["primary_work"], "plumbing services") == []
