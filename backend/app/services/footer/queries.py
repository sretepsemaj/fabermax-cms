from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.footer import FooterRead
from app.services.footer._serializers import serialize_footer
from app.services.footer.commands import ensure_footer_row


def get_footer(db: Session) -> FooterRead:
    return serialize_footer(ensure_footer_row(db))
