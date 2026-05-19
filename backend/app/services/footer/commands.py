from __future__ import annotations

from typing import Any

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.models.footer import FooterSettings
from app.schemas.footer import FooterUpdate
from app.services.footer._normalizers import blank_to_none, normalize_footer_content
from app.services.footer._serializers import serialize_footer


def get_footer_row(db: Session) -> FooterSettings | None:
    return db.get(FooterSettings, 1)


def create_default_footer_row(db: Session) -> FooterSettings:
    settings = FooterSettings(id=1, content_json=normalize_footer_content({}))
    db.add(settings)
    db.commit()
    db.refresh(settings)
    return settings


def ensure_footer_row(db: Session) -> FooterSettings:
    settings = db.get(FooterSettings, 1)
    if settings is not None:
        return settings

    return create_default_footer_row(db)


def update_footer(
    db: Session,
    payload: FooterUpdate,
) -> dict[str, Any]:
    settings = ensure_footer_row(db)

    settings.enabled = payload.enabled
    settings.layout_preset = payload.layout_preset
    settings.content_width = payload.content_width
    settings.background_color = blank_to_none(payload.background_color)
    settings.text_color = blank_to_none(payload.text_color)
    settings.text_direction = payload.text_direction

    settings.show_logo = payload.show_logo
    settings.show_site_name = payload.show_site_name
    settings.brand_layout = payload.brand_layout
    settings.logo_max_height = payload.logo_max_height

    settings.show_page_links = payload.show_page_links
    settings.show_custom_links = payload.show_custom_links
    settings.link_layout = payload.link_layout

    settings.show_tagline = payload.show_tagline
    settings.show_social_links = payload.show_social_links
    settings.show_copyright = payload.show_copyright

    settings.show_top_border = payload.show_top_border
    settings.border_color = blank_to_none(payload.border_color)
    settings.border_thickness = payload.border_thickness

    settings.content_json = normalize_footer_content(_to_plain_dict(payload.content_json))

    db.add(settings)
    db.commit()
    db.refresh(settings)

    return serialize_footer(settings)


def _to_plain_dict(value: Any) -> dict[str, Any]:
    if isinstance(value, BaseModel):
        return value.dict()
    if isinstance(value, dict):
        return value
    return {}
