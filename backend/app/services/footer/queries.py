from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.services.footer.commands import ensure_footer_row
from app.services.footer._serializers import serialize_footer


def get_footer(db: Session) -> dict[str, Any]:
    settings = ensure_footer_row(db)
    return serialize_footer(settings)
