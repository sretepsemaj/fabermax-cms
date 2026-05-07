from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.header_nav import HeaderNavSettings
from app.schemas.header_nav import HeaderNavUpdate
from app.services.header_nav._normalizers import blank_to_none
from app.services.header_nav._serializers import serialize_header_nav


def get_header_nav_row(db: Session) -> HeaderNavSettings | None:
    return db.get(HeaderNavSettings, 1)


def create_default_header_nav_row(db: Session) -> HeaderNavSettings:
    settings = HeaderNavSettings(id=1)
    db.add(settings)
    db.commit()
    db.refresh(settings)
    return settings


def ensure_header_nav_row(db: Session) -> HeaderNavSettings:
    settings = db.get(HeaderNavSettings, 1)
    if settings is not None:
        return settings

    return create_default_header_nav_row(db)


def update_header_nav(
    db: Session,
    payload: HeaderNavUpdate,
) -> dict:
    settings = ensure_header_nav_row(db)

    settings.layout_preset = payload.layout_preset
    settings.sticky = payload.sticky
    settings.header_height = payload.header_height
    settings.background_color = blank_to_none(payload.background_color)
    settings.content_width = payload.content_width
    settings.text_direction = payload.text_direction

    settings.show_site_name_with_logo = payload.show_site_name_with_logo
    settings.brand_font_size = payload.brand_font_size
    settings.brand_font_weight = payload.brand_font_weight
    settings.brand_letter_spacing = payload.brand_letter_spacing
    settings.brand_font_color = blank_to_none(payload.brand_font_color)
    settings.brand_gap = payload.brand_gap
    settings.brand_max_logo_height = payload.brand_max_logo_height

    settings.nav_font_family = blank_to_none(payload.nav_font_family)
    settings.nav_font_size = payload.nav_font_size
    settings.nav_font_weight = payload.nav_font_weight
    settings.nav_text_transform = payload.nav_text_transform
    settings.nav_letter_spacing = payload.nav_letter_spacing
    settings.link_spacing = payload.link_spacing
    settings.nav_font_color = blank_to_none(payload.nav_font_color)
    settings.nav_hover_color = blank_to_none(payload.nav_hover_color)

    settings.show_bottom_border = payload.show_bottom_border
    settings.border_color = blank_to_none(payload.border_color)
    settings.border_thickness = payload.border_thickness

    db.add(settings)
    db.commit()
    db.refresh(settings)

    return serialize_header_nav(settings)
