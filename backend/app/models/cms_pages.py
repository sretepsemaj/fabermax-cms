from __future__ import annotations

from sqlalchemy import Boolean, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.mixins import TimestampMixin


class CmsPage(Base, TimestampMixin):
    __tablename__ = "cms_pages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    path: Mapped[str] = mapped_column(
        String(255), nullable=False, unique=True, index=True
    )
    template: Mapped[str] = mapped_column(String(100), nullable=False, default="")
    published: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    show_in_nav: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    nav_label: Mapped[str | None] = mapped_column(String(255), nullable=True)
    nav_order: Mapped[int | None] = mapped_column(Integer, nullable=True)
    seo_title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    seo_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    content_json: Mapped[dict | list | None] = mapped_column(JSON, nullable=True)
