from __future__ import annotations

from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.mixins import TimestampMixin


class SiteRedirect(Base, TimestampMixin):
    """An address of the site's old website and where that page lives now.

    Filled when a site is imported, so links people kept to the old site (in
    search results, posts, emails) still arrive. The published site gets a
    small page at each old address that sends visitors on (services/redirects).
    """

    __tablename__ = "site_redirects"
    __table_args__ = (UniqueConstraint("site_id", "from_path", name="uq_site_redirects_site_from"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    site_id: Mapped[int] = mapped_column(ForeignKey("sites.id", ondelete="CASCADE"), index=True, nullable=False)
    # Paths on the site's own domain, such as /earrings/dyed-slices-3-inches.
    from_path: Mapped[str] = mapped_column(String(500), nullable=False)
    to_path: Mapped[str] = mapped_column(String(500), nullable=False)
