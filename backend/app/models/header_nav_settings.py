from __future__ import annotations

from sqlalchemy import Boolean, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.mixins import TimestampMixin


class HeaderNavSettings(Base, TimestampMixin):
    __tablename__ = "header_nav"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    layout_preset: Mapped[str] = mapped_column(String(64), nullable=False, default="logo-left-links-right")
    sticky: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    background_color: Mapped[str | None] = mapped_column(String(64), nullable=True)
    text_color: Mapped[str | None] = mapped_column(String(64), nullable=True)
    border_color: Mapped[str | None] = mapped_column(String(64), nullable=True)

    use_site_name_fallback: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    nav_font_family: Mapped[str | None] = mapped_column(String(255), nullable=True)
    nav_font_size: Mapped[str] = mapped_column(String(8), nullable=False, default="md")
    nav_font_weight: Mapped[str] = mapped_column(String(16), nullable=False, default="normal")

    brand_font_size: Mapped[str | None] = mapped_column(String(8), nullable=True)

    header_height: Mapped[str] = mapped_column(String(16), nullable=False, default="standard")
    link_spacing: Mapped[str] = mapped_column(String(16), nullable=False, default="normal")

    cta_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    cta_label: Mapped[str | None] = mapped_column(String(64), nullable=True)
    cta_href: Mapped[str | None] = mapped_column(Text, nullable=True)
    cta_background_color: Mapped[str | None] = mapped_column(String(64), nullable=True)
    cta_text_color: Mapped[str | None] = mapped_column(String(64), nullable=True)
