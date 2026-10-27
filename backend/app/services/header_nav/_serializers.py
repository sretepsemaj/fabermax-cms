from __future__ import annotations

from app.models.header_nav import HeaderNavSettings
from app.schemas.header_nav import HeaderNavRead


def serialize_header_nav(settings: HeaderNavSettings) -> HeaderNavRead:
    return HeaderNavRead.model_validate(settings, from_attributes=True)
