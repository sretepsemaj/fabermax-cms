"""Bring the database to the latest revision, as a deliberate step.

Usage, from the repository root, after a backup:
  .venv/bin/python backend/app/utils/scripts/migrate.py           # report only
  .venv/bin/python backend/app/utils/scripts/migrate.py --apply

For the live installation, which sets CMS_MIGRATE_ON_START=false so the
backend never changes the database on its own; ops/deploy.sh runs this after
backing up. In development the backend migrates on start and this is not
needed.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[3]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

if __name__ == "__main__":
    # Run by hand: the same database and keys as `make backend`. Not on
    # import, so tests never pick up local settings.
    from app.utils.scripts._env import load_local_env

    load_local_env()

from app.db.migrate import current_revision, head_revision, migrate_to_head  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--apply", action="store_true", help="migrate; without it, only report")
    args = parser.parse_args(argv)

    before, head = current_revision(), head_revision()
    if before == head:
        print(f"Already at the latest revision, {head}")
        return 0
    if not args.apply:
        print(f"At revision {before or 'none'}; the latest is {head}. Back up, then run again with --apply.")
        return 0
    migrate_to_head()
    print(f"Migrated from {before or 'none'} to {current_revision()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
