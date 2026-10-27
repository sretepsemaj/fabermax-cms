from __future__ import annotations

from pathlib import Path

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import Connection, inspect, text

from app.db.legacy import adopt_pre_alembic_database
from app.db.session import engine

MIGRATIONS_DIR = Path(__file__).resolve().parent / "migrations"
BASELINE_REVISION = "0001"


def migrate_to_head() -> None:
    """Bring the database to the latest schema revision.

    A database created before Alembic is first adopted: brought to the
    baseline the old way and stamped, so the baseline never re-creates its
    existing tables.
    """
    if _is_pre_alembic_database():
        adopt_pre_alembic_database()
        _run(command.stamp, BASELINE_REVISION)
    _run(command.upgrade, "head")


def upgrade_connection_to_head(connection: Connection) -> None:
    """Migrate the database behind a connection, inside its open transaction.

    For a database other than the app's own, such as the target of
    app/utils/scripts/copy_to_postgres.py. It must not be a pre-Alembic one.
    """
    config = _config()
    config.attributes["connection"] = connection
    command.upgrade(config, "head")


def head_revision() -> str:
    head = ScriptDirectory.from_config(_config()).get_current_head()
    assert head is not None
    return head


def current_revision() -> str | None:
    """The database's revision, or None when it has none yet."""
    with engine.connect() as connection:
        if "alembic_version" not in inspect(connection).get_table_names():
            return None
        return connection.execute(text("select version_num from alembic_version")).scalar()


def _is_pre_alembic_database() -> bool:
    tables = set(inspect(engine).get_table_names())
    return bool(tables) and "alembic_version" not in tables


def _config() -> Config:
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS_DIR))
    return config


def _run(alembic_command, revision: str) -> None:
    config = _config()
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        alembic_command(config, revision)
