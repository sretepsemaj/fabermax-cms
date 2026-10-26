"""Manage platform operator access and deactivate admin accounts.

Usage, from the repository root:
  .venv/bin/python backend/app/utils/scripts/admin_access.py operator <email-or-username> [--off]
  .venv/bin/python backend/app/utils/scripts/admin_access.py deactivate <email-or-username>

The database comes from DATABASE_URL (see app/core/config.py). It is migrated
to the latest revision first, like starting the backend. Back up real data
before running this against it.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[3]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.db import SessionLocal, init_db  # noqa: E402
from app.services.auth.admin.access import (  # noqa: E402
    AdminAccessError,
    deactivate_admin_user,
    set_platform_operator,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    operator = commands.add_parser("operator", help="grant or remove platform operator access")
    operator.add_argument("login", help="email or username")
    operator.add_argument("--off", action="store_true", help="remove operator access")
    deactivate = commands.add_parser("deactivate", help="block an account and end its sessions")
    deactivate.add_argument("login", help="email or username")
    args = parser.parse_args(argv)

    init_db()
    with SessionLocal() as db:
        try:
            if args.command == "operator":
                user = set_platform_operator(db, args.login, enabled=not args.off)
                state = "is" if user.is_platform_operator else "is no longer"
                print(f"{user.email or user.username} {state} a platform operator")
            else:
                user = deactivate_admin_user(db, args.login)
                print(f"Deactivated {user.email or user.username} and ended its sessions")
        except AdminAccessError as exc:
            print(exc, file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
