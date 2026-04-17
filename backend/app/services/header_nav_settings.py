from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import HeaderNavSettings
from app.schemas.header_nav_settings import HeaderNavRead, HeaderNavUpdate


def _blank_to_none(value: str | None) -> str | None:
    if value is None:
        return None
    if value.strip() == "":
        return None
    return value


def _serialize_header_nav(header_nav: HeaderNavSettings) -> HeaderNavRead:
    return HeaderNavRead(
        id=header_nav.id,
        layout_preset=header_nav.layout_preset,
        sticky=header_nav.sticky,
        background_color=header_nav.background_color,
        text_color=header_nav.text_color,
        border_color=header_nav.border_color,
        use_site_name_fallback=header_nav.use_site_name_fallback,
        nav_font_family=header_nav.nav_font_family,
        nav_font_size=header_nav.nav_font_size,
        nav_font_weight=header_nav.nav_font_weight,
        brand_font_size=header_nav.brand_font_size,
        header_height=header_nav.header_height,
        link_spacing=header_nav.link_spacing,
        cta_enabled=header_nav.cta_enabled,
        cta_label=header_nav.cta_label,
        cta_href=header_nav.cta_href,
        cta_background_color=header_nav.cta_background_color,
        cta_text_color=header_nav.cta_text_color,
        updated_at=header_nav.updated_at,
    )


def get_or_create_header_nav(db: Session) -> HeaderNavSettings:
    header_nav = db.get(HeaderNavSettings, 1)
    if header_nav is None:
        header_nav = HeaderNavSettings(id=1)
        db.add(header_nav)
        db.commit()
        db.refresh(header_nav)
    return header_nav


def update_header_nav(db: Session, payload: HeaderNavUpdate) -> HeaderNavRead:
    header_nav = get_or_create_header_nav(db)

    header_nav.layout_preset = payload.layout_preset
    header_nav.sticky = payload.sticky

    header_nav.background_color = _blank_to_none(payload.background_color)
    header_nav.text_color = _blank_to_none(payload.text_color)
    header_nav.border_color = _blank_to_none(payload.border_color)

    header_nav.use_site_name_fallback = payload.use_site_name_fallback

    header_nav.nav_font_family = _blank_to_none(payload.nav_font_family)
    header_nav.nav_font_size = payload.nav_font_size
    header_nav.nav_font_weight = payload.nav_font_weight

    header_nav.brand_font_size = payload.brand_font_size

    header_nav.header_height = payload.header_height
    header_nav.link_spacing = payload.link_spacing

    header_nav.cta_enabled = payload.cta_enabled
    header_nav.cta_label = _blank_to_none(payload.cta_label)
    header_nav.cta_href = _blank_to_none(payload.cta_href)
    header_nav.cta_background_color = _blank_to_none(payload.cta_background_color)
    header_nav.cta_text_color = _blank_to_none(payload.cta_text_color)

    db.commit()
    db.refresh(header_nav)
    return _serialize_header_nav(header_nav)


def read_header_nav(db: Session) -> HeaderNavRead:
    return _serialize_header_nav(get_or_create_header_nav(db))
