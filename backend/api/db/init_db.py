from __future__ import annotations

from api.db.base import Base
from api.db.session import engine


def init_db() -> None:
    from api import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
