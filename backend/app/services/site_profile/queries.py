from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.site_profile import SiteProfileRead
from app.services.site_profile._serializers import serialize_site_profile
from app.services.site_profile.commands import ensure_site_profile_row


def get_site_profile(db: Session) -> SiteProfileRead:
    row = ensure_site_profile_row(db)
    return serialize_site_profile(row)
