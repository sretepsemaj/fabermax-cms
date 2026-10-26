from __future__ import annotations

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import inspect, text

from app.db import Base, engine
from app.db.legacy import PreAlembicDatabaseError
from app.db.migrate import BASELINE_REVISION, MIGRATIONS_DIR, migrate_to_head
from tests.support.db import sqlite_only


def _schema_differences() -> list[object]:
    with engine.connect() as connection:
        context = MigrationContext.configure(connection, opts={"compare_type": True})
        return list(compare_metadata(context, Base.metadata))


def _version() -> str | None:
    with engine.connect() as connection:
        return connection.execute(text("select version_num from alembic_version")).scalar()


def test_migrations_match_the_models(fresh_db: None) -> None:
    # Fails when a model changes without a migration: run `make migration m="..."`.
    assert _schema_differences() == []


def test_migrating_again_changes_nothing(fresh_db: None) -> None:
    before = _version()

    migrate_to_head()

    assert _version() == before
    assert _schema_differences() == []


@sqlite_only
def test_pre_alembic_database_is_adopted(fresh_db: None) -> None:
    # Rebuild the database the way the app did before Alembic: the baseline
    # schema, missing a column that used to be added by hand and with no
    # alembic_version table. Later revisions change existing tables, so the
    # current models would not be a pre-Alembic shape.
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS_DIR))
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        command.downgrade(config, BASELINE_REVISION)
    with engine.begin() as connection:
        connection.execute(text("drop table alembic_version"))
        connection.execute(text("drop index ix_admin_users_email"))
        connection.execute(text("alter table admin_users drop column email"))
        connection.execute(text("insert into cms_pages (title, path, template, published, show_in_nav, created_at, updated_at) values ('Home', '/', 'home', 1, 0, '2026-01-01', '2026-01-01')"))

    migrate_to_head()

    columns = {column["name"] for column in inspect(engine).get_columns("admin_users")}
    assert "email" in columns
    version = _version()
    assert version is not None and version >= BASELINE_REVISION
    assert _schema_differences() == []
    with engine.connect() as connection:
        assert connection.execute(text("select count(*) from cms_pages")).scalar() == 1


def test_pre_alembic_database_missing_a_table_is_refused_unchanged(fresh_db: None) -> None:
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS_DIR))
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        command.downgrade(config, BASELINE_REVISION)
    with engine.begin() as connection:
        connection.execute(text("drop table alembic_version"))
        connection.execute(text("drop table admin_invites"))
    tables_before = set(inspect(engine).get_table_names())

    with pytest.raises(PreAlembicDatabaseError, match="admin_invites"):
        migrate_to_head()

    assert set(inspect(engine).get_table_names()) == tables_before
