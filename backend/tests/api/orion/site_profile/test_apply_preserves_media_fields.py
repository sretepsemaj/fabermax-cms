"""Save a reviewed profile draft via the existing Admin API using synthetic data."""
from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.api.endpoints.admin.site_profile import put_admin_site_profile
from app.db import Base
from app.schemas.orion import OrionSiteProfileProposal
from app.schemas.site_profile import (
    MediaVocabulary,
    SetupQuestion,
    SiteLocalizationReplace,
    SiteProfileReplace,
)
from app.services.site_profile.queries import get_site_profile
from tests.api.admin.site_profile.site_profile_contract import (
    site_profile_update_payload,
)
from tests.api.public.site_profile.contract import assert_site_profile_contract


def test_admin_save_of_proposed_profile_preserves_existing_media_fields() -> None:
    engine = create_engine("sqlite:///:memory:")
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as db:
            initial = SiteProfileReplace(
                profile_key="general_website",
                media_vocabulary=MediaVocabulary(roles=["home_image", "media_image"], collections=["paintings", "sculpture"]),
                localization=SiteLocalizationReplace(admin_locale="en", fallback_locale="en", enabled_locales=["en"]),
                template_defaults={"media": {"display": {"layout": "grid"}}},
                setup_questions=[SetupQuestion(key="inventory_groups", question="How should inventory be grouped?", examples=["paintings", "sculpture"])],
                metadata={"source": "existing"},
            )
            put_admin_site_profile(initial, None, db)
            current = get_site_profile(db)
            proposal = OrionSiteProfileProposal(
                profile_key="plumber_site", profile_version="1", label="Plumber",
                description="Plumbing services.", status="active", is_active=True,
                agent_notes="Reviewed setup draft.", metadata={"primary_work": "plumbing services"},
            )
            # Like the normal save form, overlay owned draft fields on the current
            # profile. The proposal is not a replacement for media/localization data.
            current_data = current.model_dump(mode="json")
            assert_site_profile_contract(current_data)
            payload = site_profile_update_payload(current_data)
            payload.update(proposal.model_dump(include={
                "profile_key", "profile_version", "label", "description",
                "status", "agent_notes",
            }))
            payload["metadata"] = {**current.metadata, **proposal.metadata}
            response = put_admin_site_profile(SiteProfileReplace.model_validate(payload), None, db)
            assert response.ok and response.meta.action == "update"
            assert response.data is not None
            saved = get_site_profile(db)
            assert saved == response.data
            assert_site_profile_contract(saved.model_dump(mode="json"))
            assert saved.profile_key == proposal.profile_key
            assert saved.label == proposal.label
            assert saved.description == proposal.description
            assert saved.agent_notes == proposal.agent_notes
            assert saved.media_vocabulary == current.media_vocabulary
            assert saved.setup_questions == current.setup_questions
            assert saved.template_defaults == current.template_defaults
            assert saved.localization == current.localization
            assert saved.metadata["source"] == "existing"
            assert saved.metadata["primary_work"] == "plumbing services"
    finally:
        engine.dispose()
