from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.services.header_nav.commands import get_or_create_header_nav
from app.services.header_nav._serializers import serialize_header_nav


def read_header_nav(db: Session) -> dict[str, Any]:
    settings = get_or_create_header_nav(db)
    return serialize_header_nav(settings)
