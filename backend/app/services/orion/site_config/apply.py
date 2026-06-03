from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.orion import OrionSitePatchProposal, OrionSiteProposal
from app.schemas.site_config import SiteConfigRead
from app.services.orion.site_config.patch import patch_site_config_from_proposal
from app.services.orion.site_config.post import post_site_config_from_proposal


def apply_site_proposal(
    db: Session,
    proposal: OrionSiteProposal,
) -> SiteConfigRead:
    return post_site_config_from_proposal(db, proposal)


def apply_site_patch_proposal(
    db: Session,
    patch: OrionSitePatchProposal,
) -> SiteConfigRead:
    return patch_site_config_from_proposal(db, patch)
