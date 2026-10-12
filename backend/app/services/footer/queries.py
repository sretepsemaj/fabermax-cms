from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.services.footer._serializers import serialize_footer_with_site_defaults
from app.services.footer.commands import ensure_footer_row
from app.services.site_config.queries import get_site_config


def get_footer(db: Session) -> dict[str, Any]:
    settings = ensure_footer_row(db)
    site_config = get_site_config(db)
    return serialize_footer_with_site_defaults(settings, site_config)
