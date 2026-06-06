from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.orion import OrionSiteProposal
from app.schemas.site_config import SiteConfigRead
from app.services.orion.site_config.apply import apply_site_config_proposal


def post_site_config_from_proposal(
    db: Session,
    proposal: OrionSiteProposal,
) -> SiteConfigRead:
    return apply_site_config_proposal(db, proposal)
