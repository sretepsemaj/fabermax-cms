from __future__ import annotations

from sqlalchemy import (
    JSON,
    Boolean,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    false,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.mixins import SiteOwnedMixin, TimestampMixin


class CmsPage(Base, SiteOwnedMixin, TimestampMixin):
    __tablename__ = "cms_pages"
    __table_args__ = (UniqueConstraint("site_id", "path", name="uq_cms_pages_site_path"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # Route identity
    title: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    path: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    template: Mapped[str] = mapped_column(String(100), nullable=False, default="")

    # Private importer provenance: [source gallery URL, unsuffixed category route].
    # Unmarked rows (including pre-existing pages) are never inferred to be generated.
    recipe_gallery_origin: Mapped[list[str] | None] = mapped_column(JSON(none_as_null=True), nullable=True)

    # Publishing
    published: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # Navigation
    show_in_nav: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    show_children_as_dropdown: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())
    nav_label: Mapped[str | None] = mapped_column(String(255), nullable=True)
    nav_order: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # The page this one sits under in the menu, one level deep: Jewelry ▸ Earrings.
    nav_parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("cms_pages.id", ondelete="SET NULL"), nullable=True, index=True
    )

    # SEO: review state is private to the admin list.
    seo_unchecked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=false())
    seo_title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    seo_description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Template-owned content/config
    content_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)