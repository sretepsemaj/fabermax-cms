from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.header_nav import HeaderNavRead
from app.services.header_nav._serializers import serialize_header_nav
from app.services.header_nav.commands import ensure_header_nav_row


def get_header_nav(db: Session) -> HeaderNavRead:
    return serialize_header_nav(ensure_header_nav_row(db))
