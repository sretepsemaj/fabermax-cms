from __future__ import annotations

from sqlalchemy import Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.mixins import TimestampMixin


class SiteSettings(Base, TimestampMixin):
    __tablename__ = "site_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    site_name: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    logo_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    primary_font: Mapped[str | None] = mapped_column(String(255), nullable=True)
    heading_font: Mapped[str | None] = mapped_column(String(255), nullable=True)
    theme_json: Mapped[dict | list | None] = mapped_column(JSON, nullable=True)
    default_seo_title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    default_seo_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    footer_text: Mapped[str | None] = mapped_column(Text, nullable=True)
