from __future__ import annotations

from sqlalchemy import Boolean, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.mixins import SiteOwnedMixin, TimestampMixin


class HeaderNavSettings(Base, SiteOwnedMixin, TimestampMixin):
    __tablename__ = "header_nav_settings"
    # One row per site.
    __table_args__ = (UniqueConstraint("site_id", name="uq_header_nav_settings_site"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # layout / shell
    layout_preset: Mapped[str] = mapped_column(
        String(64), nullable=False, default="logo-site-inline-split"
    )
    sticky: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    header_height: Mapped[str] = mapped_column(
        String(16), nullable=False, default="standard"
    )
    content_width: Mapped[str] = mapped_column(
        String(16), nullable=False, default="site"
    )
    text_direction: Mapped[str] = mapped_column(
        String(8), nullable=False, default="ltr"
    )

    # brand display
    show_site_name_with_logo: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    brand_font_size: Mapped[str] = mapped_column(
        String(16), nullable=False, default="md"
    )
    brand_font_weight: Mapped[str] = mapped_column(
        String(16), nullable=False, default="semibold"
    )
    brand_letter_spacing: Mapped[str] = mapped_column(
        String(16), nullable=False, default="normal"
    )
    brand_gap: Mapped[str] = mapped_column(String(16), nullable=False, default="normal")

    # logo
    brand_max_logo_height: Mapped[str] = mapped_column(
        String(16), nullable=False, default="md"
    )

    # navigation
    nav_font_size: Mapped[str] = mapped_column(String(16), nullable=False, default="md")
    nav_font_weight: Mapped[str] = mapped_column(
        String(16), nullable=False, default="normal"
    )
    nav_text_transform: Mapped[str] = mapped_column(
        String(16), nullable=False, default="none"
    )
    nav_letter_spacing: Mapped[str] = mapped_column(
        String(16), nullable=False, default="normal"
    )
    link_spacing: Mapped[str] = mapped_column(
        String(16), nullable=False, default="normal"
    )

    # border
    show_bottom_border: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )
    border_thickness: Mapped[str] = mapped_column(
        String(16), nullable=False, default="thin"
    )

    # one extra link after the menu's pages (DES-HDR-3); both empty means none
    extra_link_label: Mapped[str] = mapped_column(String(40), nullable=False, default="", server_default="")
    extra_link_href: Mapped[str] = mapped_column(String(500), nullable=False, default="", server_default="")
