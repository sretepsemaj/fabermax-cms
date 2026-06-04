from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.orion import OrionSiteProfileProposal
from app.schemas.site_profile import SiteProfileRead, SiteProfileUpdate
from app.services.orion.site_profile._default_pages import ensure_site_profile_default_pages
from app.services.site_profile.commands import update_site_profile
from app.services.site_profile.queries import get_site_profile


def apply_site_profile_proposal(
    db: Session,
    proposal: OrionSiteProfileProposal,
) -> SiteProfileRead:
    current = get_site_profile(db)
    default_pages_result = ensure_site_profile_default_pages(db, proposal)
    metadata = dict(current.metadata or {})
    metadata.update(proposal.metadata or {})
    metadata["orion_default_pages"] = default_pages_result

    payload = SiteProfileUpdate(
        profile_key=proposal.profile_key,
        profile_version=proposal.profile_version,
        label=proposal.label,
        description=proposal.description,
        status=proposal.status,
        is_active=proposal.is_active,
        media_vocabulary=proposal.media_vocabulary,
        localization=current.localization,
        enabled_templates=proposal.enabled_templates,
        default_pages=proposal.default_pages,
        template_defaults=current.template_defaults,
        setup_questions=proposal.setup_questions,
        agent_notes=proposal.agent_notes,
        metadata=metadata,
    )

    return update_site_profile(db, payload)
