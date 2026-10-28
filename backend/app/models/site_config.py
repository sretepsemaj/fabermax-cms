from __future__ import annotations

from sqlalchemy import JSON, Integer, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.mixins import SiteOwnedMixin, TimestampMixin


class SiteConfig(Base, SiteOwnedMixin, TimestampMixin):
    __tablename__ = "site_config_settings"
    # One row per site.
    __table_args__ = (UniqueConstraint("site_id", name="uq_site_config_settings_site"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    identity_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    theme_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    seo_defaults_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    # The site's look and voice in a few plain sentences, for the owner and for
    # Orion's agents to keep new sections matching. Admin only: not public,
    # not in the export.
    style_guide: Mapped[str] = mapped_column(Text, nullable=False, default="", server_default="")
