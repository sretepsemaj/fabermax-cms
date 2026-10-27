from __future__ import annotations

from importlib import import_module
from typing import Any

from alembic import context
from sqlalchemy import create_engine

from app.core.config import DATABASE_URL
from app.db.base import Base

import_module("app.models")

config = context.config
target_metadata = Base.metadata


def _configure(**options: Any) -> None:
    context.configure(
        target_metadata=target_metadata,
        # SQLite cannot ALTER most constraints in place; batch mode rebuilds the table.
        render_as_batch=True,
        compare_type=True,
        **options,
    )


def run_migrations_offline() -> None:
    _configure(url=DATABASE_URL, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    # app.db.migrate passes the app's own connection; the CLI opens one from DATABASE_URL.
    connection = config.attributes.get("connection")
    if connection is not None:
        _configure(connection=connection)
        with context.begin_transaction():
            context.run_migrations()
        return

    engine = create_engine(DATABASE_URL)
    with engine.begin() as cli_connection:
        _configure(connection=cli_connection)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
