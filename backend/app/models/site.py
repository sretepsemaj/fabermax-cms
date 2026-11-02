from __future__ import annotations

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.mixins import TimestampMixin


class Site(Base, TimestampMixin):
    """One customer website. Every content row belongs to exactly one site."""

    __tablename__ = "sites"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    # Stable external identity for URLs, storage folders and export names, so
    # internal ids never leak.
    public_id: Mapped[str] = mapped_column(String(36), unique=True, index=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    # Where the site is in a sale: "customer", "demo" (built to show a
    # business before they buy) or "said_no" (kept, to try again later). Only
    # a customer site may go public: see services/sites/stage.py.
    stage: Mapped[str] = mapped_column(String(16), nullable=False, default="customer", server_default="customer")
