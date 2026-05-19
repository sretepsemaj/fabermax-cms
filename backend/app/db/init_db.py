from __future__ import annotations

from importlib import import_module

from sqlalchemy import inspect, text

from app.db.base import Base
from app.db.session import engine


def init_db() -> None:
    import_module("app.models")
    Base.metadata.create_all(bind=engine)

    if engine.dialect.name != "sqlite":
        return

    inspector = inspect(engine)
    if "site_profiles" not in inspector.get_table_names():
        return

    columns = {column["name"] for column in inspector.get_columns("site_profiles")}
    if "localization_json" in columns:
        return

    with engine.begin() as connection:
        connection.execute(
            text("ALTER TABLE site_profiles ADD COLUMN localization_json JSON NOT NULL DEFAULT '{}'")
        )
