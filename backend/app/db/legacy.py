from __future__ import annotations

from importlib import import_module

from sqlalchemy import inspect, text

from app.db.base import Base
from app.db.session import engine

# Brings a database created before Alembic to the baseline schema (revision
# 0001), exactly as startup used to: create missing tables, then add columns
# that were added by hand. app.db.migrate then stamps it. Remove this module
# once every deployed database carries an alembic_version table.


def adopt_pre_alembic_database() -> None:
    import_module("app.models")
    Base.metadata.create_all(bind=engine)

    if engine.dialect.name != "sqlite":
        return

    _sqlite_migrate_admin_users()
    _sqlite_migrate_site_profiles()


def _sqlite_add_column_if_missing(
    table_name: str,
    column_name: str,
    column_definition: str,
) -> None:
    inspector = inspect(engine)
    if table_name not in inspector.get_table_names():
        return

    columns = {column["name"] for column in inspector.get_columns(table_name)}
    if column_name in columns:
        return

    with engine.begin() as connection:
        connection.execute(
            text(
                f"ALTER TABLE {table_name} "
                f"ADD COLUMN {column_name} {column_definition}"
            )
        )


def _sqlite_migrate_admin_users() -> None:
    _sqlite_add_column_if_missing("admin_users", "email", "VARCHAR(320)")
    _sqlite_add_column_if_missing("admin_users", "signup_completed_at", "DATETIME")
    _sqlite_add_column_if_missing("admin_users", "email_verified_at", "DATETIME")

    inspector = inspect(engine)
    if "admin_users" not in inspector.get_table_names():
        return

    with engine.begin() as connection:
        connection.execute(
            text(
                "CREATE UNIQUE INDEX IF NOT EXISTS ix_admin_users_email "
                "ON admin_users (email)"
            )
        )


def _sqlite_migrate_site_profiles() -> None:
    _sqlite_add_column_if_missing(
        "site_profiles",
        "localization_json",
        "JSON NOT NULL DEFAULT '{}'",
    )
