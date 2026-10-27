from __future__ import annotations

from sqlalchemy import JSON, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models.mixins import TimestampMixin
from app.models.site import Site


class SitePublishTarget(Base, TimestampMixin):
    """Where a site's static export is published: one GitHub repository per site."""

    __tablename__ = "site_publish_targets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    site_id: Mapped[int] = mapped_column(
        ForeignKey("sites.id", ondelete="CASCADE"), unique=True, index=True, nullable=False
    )
    provider: Mapped[str] = mapped_column(String(32), nullable=False, default="github")
    owner: Mapped[str] = mapped_column(String(255), nullable=False)
    repo: Mapped[str] = mapped_column(String(255), nullable=False)
    remote_url: Mapped[str] = mapped_column(String(512), nullable=False)
    branch: Mapped[str] = mapped_column(String(255), nullable=False, default="main")
    # The customer's own domain, written to the repository's CNAME file on publish.
    custom_domain: Mapped[str | None] = mapped_column(String(253), nullable=True)
    # The domain's mail (MX) records as first seen, to warn if a DNS change moves them.
    custom_domain_mx_json: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)

    site: Mapped[Site] = relationship()
