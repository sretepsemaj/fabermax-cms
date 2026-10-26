"""Clean up storage from before per-site folders (tenancy plan Phase 4b).

Usage, from the repository root:
  .venv/bin/python backend/app/utils/scripts/site_storage.py move-legacy-deploy-keys [--apply]
  .venv/bin/python backend/app/utils/scripts/site_storage.py remove-legacy-media [--apply]

Without --apply nothing changes; the command lists what it would do.
move-legacy-deploy-keys moves each site's deploy key from <keys>/<repo>/ to
<keys>/sites/<public_id>/. remove-legacy-media deletes old <media>/images
files only where an identical copy exists in the original site's folder.
The database comes from DATABASE_URL and is migrated first, like starting the
backend. Back up real data before running with --apply.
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

from app.db import SessionLocal, init_db  # noqa: E402
from app.services.sites.storage import move_legacy_deploy_keys, remove_legacy_media  # noqa: E402

COMMANDS = {
    "move-legacy-deploy-keys": move_legacy_deploy_keys,
    "remove-legacy-media": remove_legacy_media,
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=sorted(COMMANDS))
    parser.add_argument("--apply", action="store_true", help="make the changes instead of listing them")
    args = parser.parse_args(argv)

    init_db()
    with SessionLocal() as db:
        report = COMMANDS[args.command](db, apply=args.apply)

    verb = "Done" if args.apply else "Would do"
    for line in report.done:
        print(f"{verb}: {line}")
    for line in report.kept:
        print(f"Kept: {line}")
    if not report.done and not report.kept:
        print("Nothing to do")
    if not args.apply and report.done:
        print("Run again with --apply to make these changes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
