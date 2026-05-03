from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.models.header_nav_settings import HeaderNavSettings


def get_or_create_header_nav(db: Session) -> HeaderNavSettings:
    settings = db.query(HeaderNavSettings).filter(HeaderNavSettings.id == 1).first()
    if settings:
        return settings

    settings = HeaderNavSettings(id=1)
    db.add(settings)
    db.commit()
    db.refresh(settings)
    return settings


def _blank_to_none(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def _serialize_header_nav(settings: HeaderNavSettings) -> dict[str, Any]:
    return {
        "id": settings.id,
        "layout_preset": settings.layout_preset,
        "sticky": settings.sticky,
        "header_height": settings.header_height,
        "background_color": settings.background_color,
        "content_width": settings.content_width,
        "text_direction": settings.text_direction,
        "show_site_name_with_logo": settings.show_site_name_with_logo,
        "brand_font_size": settings.brand_font_size,
        "brand_font_weight": settings.brand_font_weight,
        "brand_letter_spacing": settings.brand_letter_spacing,
        "brand_font_color": settings.brand_font_color,
        "brand_gap": settings.brand_gap,
        "brand_max_logo_height": settings.brand_max_logo_height,
        "nav_font_family": settings.nav_font_family,
        "nav_font_size": settings.nav_font_size,
        "nav_font_weight": settings.nav_font_weight,
        "nav_text_transform": settings.nav_text_transform,
        "nav_letter_spacing": settings.nav_letter_spacing,
        "link_spacing": settings.link_spacing,
        "nav_font_color": settings.nav_font_color,
        "nav_hover_color": settings.nav_hover_color,
        "show_bottom_border": settings.show_bottom_border,
        "border_color": settings.border_color,
        "border_thickness": settings.border_thickness,
        "updated_at": settings.updated_at,
    }


def read_header_nav(db: Session) -> dict[str, Any]:
    settings = get_or_create_header_nav(db)
    return _serialize_header_nav(settings)


def update_header_nav(db: Session, payload: Any) -> dict[str, Any]:
    settings = get_or_create_header_nav(db)

    settings.layout_preset = payload.layout_preset
    settings.sticky = payload.sticky
    settings.header_height = payload.header_height
    settings.background_color = _blank_to_none(payload.background_color)
    settings.content_width = payload.content_width
    settings.text_direction = payload.text_direction

    settings.show_site_name_with_logo = payload.show_site_name_with_logo
    settings.brand_font_size = payload.brand_font_size
    settings.brand_font_weight = payload.brand_font_weight
    settings.brand_letter_spacing = payload.brand_letter_spacing
    settings.brand_font_color = _blank_to_none(payload.brand_font_color)
    settings.brand_gap = payload.brand_gap
    settings.brand_max_logo_height = payload.brand_max_logo_height

    settings.nav_font_family = _blank_to_none(payload.nav_font_family)
    settings.nav_font_size = payload.nav_font_size
    settings.nav_font_weight = payload.nav_font_weight
    settings.nav_text_transform = payload.nav_text_transform
    settings.nav_letter_spacing = payload.nav_letter_spacing
    settings.link_spacing = payload.link_spacing
    settings.nav_font_color = _blank_to_none(payload.nav_font_color)
    settings.nav_hover_color = _blank_to_none(payload.nav_hover_color)

    settings.show_bottom_border = payload.show_bottom_border
    settings.border_color = _blank_to_none(payload.border_color)
    settings.border_thickness = payload.border_thickness

    db.add(settings)
    db.commit()
    db.refresh(settings)

    return _serialize_header_nav(settings)
