from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.db.types import UTCDateTime
from app.utils.time import utc_now

if TYPE_CHECKING:
    from app.models.admin_user import AdminUser


class AdminInvite(Base):
    __tablename__ = "admin_invites"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(320), index=True, nullable=False)
    invite_token_hash: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    accepted_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    # What accepting the invite gives: a new site with this name, owned by the
    # new account, or a role on an existing site. Neither, for invites from
    # before sites, gives an account without a site.
    site_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    site_id: Mapped[int | None] = mapped_column(
        ForeignKey("sites.id", ondelete="CASCADE"), index=True, nullable=True
    )
    site_role: Mapped[str | None] = mapped_column(String(32), nullable=True)
    accepted_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("admin_users.id"), index=True, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, nullable=False
    )

    accepted_user: Mapped[AdminUser | None] = relationship(
        back_populates="accepted_invites"
    )
