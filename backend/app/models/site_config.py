from __future__ import annotations

from sqlalchemy import Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.mixins import TimestampMixin


class SiteConfig(Base, TimestampMixin):
    __tablename__ = "site_config"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    identity_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    brand_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    theme_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    seo_defaults_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
