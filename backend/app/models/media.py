from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, Boolean, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.db.types import UTCDateTime
from app.models.mixins import SiteOwnedMixin, TimestampMixin


class Media(Base, SiteOwnedMixin, TimestampMixin):
    __tablename__ = "media"
    __table_args__ = (UniqueConstraint("site_id", "file_key", name="uq_media_site_file_key"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # Stable storage/file identity
    file_key: Mapped[str] = mapped_column(String(255), index=True, nullable=False)

    # Controlled vocabulary; the values are defined in app.schemas.media_vocabulary
    media_type: Mapped[str] = mapped_column(String(64), nullable=False, default="image")
    media_role: Mapped[str] = mapped_column(
        String(100), nullable=False, default="media_image"
    )
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="draft")
    is_featured: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # File paths
    file_path: Mapped[str] = mapped_column(Text, nullable=False, default="")
    thumb_path: Mapped[str | None] = mapped_column(Text, nullable=True)

    # File metadata
    mime_type: Mapped[str | None] = mapped_column(String(255), nullable=True)
    file_size: Mapped[int | None] = mapped_column(Integer, nullable=True)
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Public URL identity
    slug: Mapped[str] = mapped_column(
        String(255), index=True, nullable=False, default=""
    )

    # Human-facing content
    title: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    alt_text: Mapped[str] = mapped_column(Text, nullable=False, default="")
    detail_display_preset: Mapped[str] = mapped_column(
        String(16), nullable=False, default="square"
    )

    # Organization / filtering
    collection: Mapped[str | None] = mapped_column(String(255), nullable=True)
    category: Mapped[str | None] = mapped_column(String(255), nullable=True)
    tags_json: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Optional display fields, not ecommerce. `price` is free display text such
    # as "$120" or "on request", never parsed as a number.
    price: Mapped[str | None] = mapped_column(String(64), nullable=True)
    # @clause MED-SIZE-1
    size: Mapped[str | None] = mapped_column(String(64), nullable=True)
    materials_json: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)

    # Soft delete
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    deleted_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
