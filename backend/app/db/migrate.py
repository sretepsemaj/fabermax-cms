from __future__ import annotations

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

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


def _is_pre_alembic_database() -> bool:
    tables = set(inspect(engine).get_table_names())
    return bool(tables) and "alembic_version" not in tables


def _run(alembic_command, revision: str) -> None:
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS_DIR))
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        alembic_command(config, revision)
