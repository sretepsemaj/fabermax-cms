from __future__ import annotations

from datetime import datetime

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.db.types import UTCDateTime
from app.utils.time import utc_now


class AdminLoginHandoff(Base):
    """A single-use code that carries a login from cms.fabermax.com to one site's address.

    Session cookies only work on the address that set them, so after logging
    in on the app's address the user is sent to their site with this code,
    and the site's address exchanges it for a session of its own.
    """

    __tablename__ = "admin_login_handoffs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("admin_users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    site_id: Mapped[int] = mapped_column(
        ForeignKey("sites.id", ondelete="CASCADE"), index=True, nullable=False
    )
    code_hash: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    # The sign-in the new session joins; see AdminSession.login_id.
    login_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    used_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
