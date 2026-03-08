from __future__ import annotations

from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from api.db import Base
from api.models.mixins import TimestampMixin


class SiteSettings(Base, TimestampMixin):
    __tablename__ = "site_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    site_name: Mapped[str] = mapped_column(String(255), nullable=False)
    logo_media_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    nav_items_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
