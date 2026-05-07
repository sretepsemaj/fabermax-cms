from __future__ import annotations

from importlib import import_module

from app.db.base import Base
from app.db.session import engine


def init_db() -> None:
    import_module("app.models")
    Base.metadata.create_all(bind=engine)
