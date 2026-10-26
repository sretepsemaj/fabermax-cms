from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.services.header_nav._serializers import (
    serialize_admin_header_nav,
    serialize_header_nav_with_site_defaults,
)
from app.services.header_nav.commands import ensure_header_nav_row
from app.services.site_config.queries import get_site_config


def get_header_nav(db: Session) -> dict[str, Any]:
    settings = ensure_header_nav_row(db)
    site_config = get_site_config(db)
    return serialize_header_nav_with_site_defaults(settings, site_config)


def get_editable_header_nav(db: Session) -> dict[str, Any]:
    settings = ensure_header_nav_row(db)
    site_config = get_site_config(db)
    return serialize_admin_header_nav(settings, site_config)
