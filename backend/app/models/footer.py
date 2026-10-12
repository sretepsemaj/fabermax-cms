from __future__ import annotations

from sqlalchemy import JSON, Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.mixins import TimestampMixin


class FooterSettings(Base, TimestampMixin):
    __tablename__ = "footer"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # layout / shell
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    layout_preset: Mapped[str] = mapped_column(
        String(64), nullable=False, default="brand-links-copyright"
    )
    content_width: Mapped[str] = mapped_column(
        String(16), nullable=False, default="site"
    )
    background_color: Mapped[str | None] = mapped_column(String(64), nullable=True)
    text_color: Mapped[str | None] = mapped_column(String(64), nullable=True)
    text_direction: Mapped[str] = mapped_column(
        String(8), nullable=False, default="ltr"
    )

    # brand display
    show_logo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    show_site_name: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    brand_layout: Mapped[str] = mapped_column(
        String(16), nullable=False, default="stacked"
    )
    logo_max_height: Mapped[str] = mapped_column(
        String(16), nullable=False, default="sm"
    )

    # links
    show_page_links: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    show_custom_links: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    link_layout: Mapped[str] = mapped_column(
        String(16), nullable=False, default="inline"
    )

    # public content blocks
    show_tagline: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    show_social_links: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    show_copyright: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # border
    show_top_border: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    border_color: Mapped[str | None] = mapped_column(String(64), nullable=True)
    border_thickness: Mapped[str] = mapped_column(
        String(16), nullable=False, default="thin"
    )

    # owner-authored public content
    content_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
