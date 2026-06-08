from __future__ import annotations

from app.schemas.orion.site_profile import OrionSiteProfileSummary
from app.services.orion.site_profile.proposal import propose_site_profile_from_summary


def test_gallery_business_type_does_not_duplicate_gallery_in_profile_key_or_label() -> None:
    summary = OrionSiteProfileSummary(
        admin_message="im a art Gallery and I have customers online",
        model_status="completed",
        site_type="gallery",
        business_type="art gallery",
        primary_work="showcases and exhibits artwork online",
        audience="customers online",
        suggested_default_pages=["Home", "Gallery", "About", "Contact"],
        suggested_templates=["home", "images", "content", "contact"],
        suggested_media_roles=["hero_image", "profile_image", "inventory_image"],
        suggested_collections=["giclee", "original", "pastels"],
    )

    proposal = propose_site_profile_from_summary(summary)

    assert proposal.profile_key == "art_gallery"
    assert proposal.label == "Art Gallery"
