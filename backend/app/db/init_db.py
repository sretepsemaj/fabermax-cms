from __future__ import annotations

from app.db.base import Base
from app.db.session import engine


def init_db() -> None:
    from app.models import (  # noqa: F401
        AdminUser,
        AdminSession,
        SiteSettings,
        SitePage,
        AboutPage,
        ContactPage,
        StoryPage,
        MediaAsset,
    )

    Base.metadata.create_all(bind=engine)
