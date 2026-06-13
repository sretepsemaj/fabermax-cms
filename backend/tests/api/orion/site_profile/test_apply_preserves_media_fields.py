from __future__ import annotations

from datetime import UTC, datetime
from typing import cast
from unittest.mock import patch

from sqlalchemy.orm import Session

from app.schemas.orion import OrionSiteProfileProposal
from app.schemas.site_profile import (
    DefaultPageDefinition,
    MediaVocabulary,
    SetupQuestion,
    SiteLocalization,
    SiteProfileRead,
)
from app.services.orion.site_profile.setup.save_post import apply_site_profile_proposal


def test_apply_site_profile_proposal_preserves_existing_media_fields() -> None:
    current = SiteProfileRead(
        id=1,
        profile_key="general_website",
        profile_version="1",
        label="General Website",
        description="General website setup.",
        status="active",
        is_active=True,
        media_vocabulary=MediaVocabulary(
            roles=["hero_image", "inventory_image"],
            collections=["paintings", "sculpture"],
        ),
        localization=SiteLocalization(
            admin_locale="en",
            fallback_locale="en",
            enabled_locales=["en"],
        ),
        enabled_templates=["home", "images", "content", "contact"],
        default_pages=[
            DefaultPageDefinition(title="Home", path="/", template="home"),
        ],
        template_defaults={"images": {"display": {"layout": "grid"}}},
        setup_questions=[
            SetupQuestion(
                key="inventory_groups",
                question="How should the inventory be grouped?",
                examples=["paintings", "sculpture"],
            )
        ],
        agent_notes="Existing site profile notes.",
        metadata={"source": "existing"},
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )

    proposal = OrionSiteProfileProposal(
        profile_key="plumber_site",
        profile_version="1",
        label="Plumber",
        description="Website for a Plumber focused on plumbing services.",
        status="active",
        is_active=True,
        enabled_templates=["home", "content", "contact"],
        default_pages=[
            DefaultPageDefinition(title="Home", path="/", template="home"),
            DefaultPageDefinition(title="Services", path="/services", template="content"),
            DefaultPageDefinition(title="Contact", path="/contact", template="contact"),
        ],
        agent_notes="Use this confirmed Orion setup context to guide page creation.",
        metadata={"site_type": "services", "primary_work": "plumbing services"},
    )

    db = cast(Session, object())

    with (
        patch("app.services.orion.site_profile.setup.save_post.get_site_profile", return_value=current),
        patch(
            "app.services.orion.site_profile.setup.save_post.ensure_site_profile_default_pages",
            return_value={"created": [], "warnings": []},
        ),
        patch("app.services.orion.site_profile.setup.save_post.update_site_profile", return_value=current) as update_mock,
    ):
        apply_site_profile_proposal(db, proposal)

    _, payload = update_mock.call_args.args
    assert payload.profile_key == "plumber_site"
    assert payload.default_pages == proposal.default_pages
    assert payload.media_vocabulary == current.media_vocabulary
    assert payload.setup_questions == current.setup_questions
