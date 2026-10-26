from __future__ import annotations

from sqlalchemy import inspect, text

from app.db.session import engine

# Brings a database created before Alembic to the baseline schema (revision
# 0001) by adding the columns that used to be added by hand at startup;
# app.db.migrate then stamps it. Remove this module once every deployed
# database carries an alembic_version table.

# Tables of revision 0001. Every pre-Alembic database the app created has all
# of them; creating a missing one from today's models would not match 0001.
BASELINE_TABLES = frozenset(
    {
        "admin_invites",
        "admin_sessions",
        "admin_users",
        "cms_pages",
        "footer",
        "header_nav",
        "media",
        "site_config",
        "site_profiles",
    }
)


class PreAlembicDatabaseError(RuntimeError):
    """A database without alembic_version that cannot be adopted safely."""


def adopt_pre_alembic_database() -> None:
    missing = BASELINE_TABLES - set(inspect(engine).get_table_names())
    if missing:
        raise PreAlembicDatabaseError(
            "Cannot adopt this database: it has no alembic_version table and is missing "
            f"{', '.join(sorted(missing))}. It was left unchanged; restore it from a backup "
            "or start from an empty database."
        )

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
