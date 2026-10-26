"""Copy a SQLite CMS database into an empty Postgres database.

Usage, from the repository root:
  TARGET_DATABASE_URL=postgresql+psycopg:///fabermax_cms \\
    .venv/bin/python backend/app/utils/scripts/copy_to_postgres.py [--source backend/data/app.db] [--apply]

Tenancy plan Phase 7. The source is opened read only and must be at the
latest revision (start the backend on it once). The target must hold no CMS
rows. The target is migrated to the latest revision and every table copied
in one transaction; row counts are compared table by table. Without --apply
that transaction is rolled back, so the run only proves the copy would work.

Media files and exports stay where they are; only the database moves.
"""

from __future__ import annotations

import argparse
import os
import sys
from importlib import import_module
from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import Connection, Integer, create_engine, func, inspect, select, text
from sqlalchemy.engine import make_url

BACKEND_ROOT = Path(__file__).resolve().parents[3]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

if __name__ == "__main__":
    # Run by hand: the same database and keys as `make backend`. Not on
    # import, so tests never pick up local settings.
    from app.utils.scripts._env import load_local_env

    load_local_env()

from app.core.config import DB_PATH  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.migrate import MIGRATIONS_DIR, upgrade_connection_to_head  # noqa: E402

# Registers every table on Base.metadata.
import_module("app.models")

BATCH_SIZE = 500


class CopyRefused(RuntimeError):
    """A check failed before anything was written."""


def _head_revision() -> str:
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS_DIR))
    head = ScriptDirectory.from_config(config).get_current_head()
    assert head is not None
    return head


def _source_revision(source: Connection) -> str | None:
    if "alembic_version" not in inspect(source).get_table_names():
        return None
    return source.execute(text("select version_num from alembic_version")).scalar()


def _check_target_empty(target: Connection) -> None:
    existing = set(inspect(target).get_table_names())
    for table in Base.metadata.sorted_tables:
        if table.name in existing and target.execute(select(func.count()).select_from(table)).scalar():
            raise CopyRefused(f"The target already has rows in {table.name}; it must be empty")


def _reset_sequence(target: Connection, table_name: str) -> None:
    # Rows were copied with their ids; new rows must continue after them.
    target.execute(
        text(
            f"select setval(pg_get_serial_sequence('{table_name}', 'id'), "
            f'coalesce(max(id), 1), max(id) is not null) from "{table_name}"'
        )
    )


def copy_database(source_url: str, target_url: str, *, apply: bool) -> dict[str, int]:
    """Row counts per table, copied and verified; committed only when `apply`."""
    if make_url(target_url).get_backend_name() != "postgresql":
        raise CopyRefused("The target must be a postgresql:// database")

    source_engine = create_engine(source_url)
    target_engine = create_engine(target_url)
    counts: dict[str, int] = {}
    try:
        with source_engine.connect() as source, target_engine.connect() as target:
            revision, head = _source_revision(source), _head_revision()
            if revision != head:
                raise CopyRefused(
                    f"The source is at revision {revision or 'none'}, not {head}; "
                    "start the backend on it once to migrate it"
                )
            transaction = target.begin()
            try:
                _check_target_empty(target)
                upgrade_connection_to_head(target)
                for table in Base.metadata.sorted_tables:
                    rows = [dict(row) for row in source.execute(select(table)).mappings()]
                    for start in range(0, len(rows), BATCH_SIZE):
                        target.execute(table.insert(), rows[start : start + BATCH_SIZE])
                    copied = target.execute(select(func.count()).select_from(table)).scalar_one()
                    if copied != len(rows):
                        raise CopyRefused(f"{table.name}: {len(rows)} rows read but {copied} in the target")
                    id_column = table.columns.get("id")
                    if id_column is not None and isinstance(id_column.type, Integer):
                        _reset_sequence(target, table.name)
                    counts[table.name] = copied
            except Exception:
                transaction.rollback()
                raise
            if apply:
                transaction.commit()
            else:
                transaction.rollback()
    finally:
        source_engine.dispose()
        target_engine.dispose()
    return counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", default=str(DB_PATH), help="SQLite database file; defaults to DB_PATH")
    parser.add_argument("--apply", action="store_true", help="commit the copy; without it the copy is rolled back")
    args = parser.parse_args(argv)

    target_url = (os.environ.get("TARGET_DATABASE_URL") or "").strip()
    if not target_url:
        print("Set TARGET_DATABASE_URL to the Postgres database to copy into", file=sys.stderr)
        return 2
    source_path = Path(args.source).resolve()
    if not source_path.is_file():
        print(f"No SQLite database at {source_path}", file=sys.stderr)
        return 2

    source_url = f"sqlite:///file:{source_path}?mode=ro&uri=true"
    try:
        counts = copy_database(source_url, target_url, apply=args.apply)
    except CopyRefused as exc:
        print(exc, file=sys.stderr)
        return 1

    for name, count in counts.items():
        print(f"{name}: {count}")
    if args.apply:
        print(f"Copied {sum(counts.values())} rows; the source is unchanged")
    else:
        print(f"Checked {sum(counts.values())} rows; nothing was written. Run again with --apply to copy.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
