from __future__ import annotations

from sqlalchemy import Boolean, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.mixins import TimestampMixin


class SiteProfile(Base, TimestampMixin):
    __tablename__ = "site_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    profile_key: Mapped[str] = mapped_column(String(100), nullable=False, default="general_website")
    profile_version: Mapped[str] = mapped_column(String(50), nullable=False, default="1")
    label: Mapped[str] = mapped_column(String(255), nullable=False, default="General Website")
    description: Mapped[str] = mapped_column(Text, nullable=False, default="General website setup.")
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="active")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    media_vocabulary_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    localization_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    enabled_templates_json: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    default_pages_json: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    template_defaults_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    setup_questions_json: Mapped[list] = mapped_column(JSON, nullable=False, default=list)

    agent_notes: Mapped[str] = mapped_column(Text, nullable=False, default="")
    metadata_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
