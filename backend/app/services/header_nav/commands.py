from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.header_nav import HeaderNavSettings
from app.schemas.header_nav import HeaderNavRead, HeaderNavReplace
from app.services.header_nav._serializers import serialize_header_nav
from app.services.sites.context import active_site_id


def create_default_header_nav_row(db: Session, *, commit: bool = True) -> HeaderNavSettings:
    settings = HeaderNavSettings(site_id=active_site_id(db))
    db.add(settings)
    db.commit() if commit else db.flush()
    db.refresh(settings)
    return settings


def ensure_header_nav_row(db: Session, *, commit: bool = True) -> HeaderNavSettings:
    settings = db.execute(
        select(HeaderNavSettings).where(HeaderNavSettings.site_id == active_site_id(db))
    ).scalar_one_or_none()
    if settings is not None:
        return settings

    return create_default_header_nav_row(db, commit=commit)


def replace_header_nav(
    db: Session,
    payload: HeaderNavReplace,
    *,
    commit: bool = True,
) -> HeaderNavRead:
    settings = ensure_header_nav_row(db, commit=commit)

    settings.layout_preset = payload.layout_preset
    settings.sticky = payload.sticky
    settings.header_height = payload.header_height
    settings.content_width = payload.content_width
    settings.text_direction = payload.text_direction

    settings.show_site_name_with_logo = payload.show_site_name_with_logo
    settings.brand_font_size = payload.brand_font_size
    settings.brand_font_weight = payload.brand_font_weight
    settings.brand_letter_spacing = payload.brand_letter_spacing
    settings.brand_gap = payload.brand_gap
    settings.brand_max_logo_height = payload.brand_max_logo_height

    settings.nav_font_size = payload.nav_font_size
    settings.nav_font_weight = payload.nav_font_weight
    settings.nav_text_transform = payload.nav_text_transform
    settings.nav_letter_spacing = payload.nav_letter_spacing
    settings.link_spacing = payload.link_spacing

    settings.show_bottom_border = payload.show_bottom_border
    settings.border_thickness = payload.border_thickness

    settings.extra_link_label = payload.extra_link_label
    settings.extra_link_href = payload.extra_link_href

    db.add(settings)
    db.commit() if commit else db.flush()
    db.refresh(settings)

    return serialize_header_nav(settings)
