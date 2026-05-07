from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.services.header_nav.commands import ensure_header_nav_row
from app.services.header_nav._serializers import serialize_header_nav


def get_header_nav(db: Session) -> dict[str, Any]:
    settings = ensure_header_nav_row(db)
    return serialize_header_nav(settings)
