from __future__ import annotations

from sqlalchemy import Boolean, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.mixins import TimestampMixin


class AboutPage(Base, TimestampMixin):
    __tablename__ = "about_page"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    hero_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    hero_title: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    hero_subtitle: Mapped[str] = mapped_column(Text, nullable=False, default="")
    people_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
