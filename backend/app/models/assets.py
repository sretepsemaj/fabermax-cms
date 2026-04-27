from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.mixins import TimestampMixin


class Asset(Base, TimestampMixin):
    __tablename__ = "assets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # Stable storage/file identity
    file_key: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)

    # Controlled vocabulary
    asset_type: Mapped[str] = mapped_column(String(64), nullable=False, default="image")
    asset_role: Mapped[str] = mapped_column(String(100), nullable=False, default="photo")
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="draft")

    # File paths
    original_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    public_path: Mapped[str] = mapped_column(Text, nullable=False, default="")
    preview_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    thumb_path: Mapped[str | None] = mapped_column(Text, nullable=True)

    # File metadata
    mime_type: Mapped[str | None] = mapped_column(String(255), nullable=True)
    file_size: Mapped[int | None] = mapped_column(Integer, nullable=True)
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Public URL identity
    slug: Mapped[str] = mapped_column(String(255), index=True, nullable=False, default="")
    canonical_path: Mapped[str] = mapped_column(Text, nullable=False, default="")
    url_locked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # Human-facing content
    title: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    alt_text: Mapped[str] = mapped_column(Text, nullable=False, default="")
    caption: Mapped[str] = mapped_column(Text, nullable=False, default="")

    # Organization / filtering
    collection: Mapped[str | None] = mapped_column(String(255), nullable=True)
    category: Mapped[str | None] = mapped_column(String(255), nullable=True)
    tags_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Optional inventory/display fields, not ecommerce
    price: Mapped[str | None] = mapped_column(String(64), nullable=True)
    sku: Mapped[str | None] = mapped_column(String(100), nullable=True)
    materials_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")

    # Soft delete
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Future escape hatch
    metadata_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")