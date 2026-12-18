"""Manage accounts, sites and who may work on which site.

Usage, from the repository root:
  .venv/bin/python backend/app/utils/scripts/admin_access.py operator <email-or-username> [--off]
  .venv/bin/python backend/app/utils/scripts/admin_access.py deactivate <email-or-username>
  .venv/bin/python backend/app/utils/scripts/admin_access.py create-user <email>
  .venv/bin/python backend/app/utils/scripts/admin_access.py set-password <email-or-username>
  .venv/bin/python backend/app/utils/scripts/admin_access.py create-site "<site name>" [--slug <slug>]
  .venv/bin/python backend/app/utils/scripts/admin_access.py add-member <email-or-username> <site-slug> [--role owner|editor]
  .venv/bin/python backend/app/utils/scripts/admin_access.py delete-site <site-slug> [--apply --confirm <site-slug>]

delete-site only lists what would go (pages, pictures, domains, repository,
folders) unless given --apply and the slug again with --confirm.

create-user and set-password take the password from ADMIN_NEW_PASSWORD; without
it they generate one and print it once. Passwords are never command arguments,
so they stay out of shell history and process lists.

The database comes from DATABASE_URL (see app/core/config.py). It is migrated
to the latest revision first, like starting the backend. Back up real data
before running this against it.
"""

from __future__ import annotations

import argparse
import os
import secrets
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

from fastapi import HTTPException  # noqa: E402

from app.db import SessionLocal, init_db  # noqa: E402
from app.services.auth.admin.access import (  # noqa: E402
    SITE_ROLES,
    AdminAccessError,
    add_site_member,
    create_admin_user,
    deactivate_admin_user,
    set_admin_password,
    set_platform_operator,
)
from app.services.auth.admin.invites import validate_password_for_signup  # noqa: E402
from app.services.errors import DomainError  # noqa: E402
from app.services.sites.delete import SiteDeleteError, SiteDeleteReport, delete_site  # noqa: E402
from app.services.sites.setup import create_new_site  # noqa: E402


def _new_password() -> tuple[str, bool]:
    supplied = os.environ.get("ADMIN_NEW_PASSWORD", "")
    if supplied:
        return supplied, False
    # About 1 in 28 random strings is letters only, which the signup rules
    # refuse; draw again until one passes them.
    while True:
        password = secrets.token_urlsafe(12)
        try:
            validate_password_for_signup(password)
        except HTTPException:
            continue
        return password, True


def _print_delete(report: SiteDeleteReport) -> None:
    print(f"Site {report.name!r} (slug {report.slug})")
    for table, count in sorted(report.rows.items()):
        print(f"  {table}: {count}")
    print(f"  domains: {', '.join(report.domains) or 'none'}")
    print(f"  publish repository: {report.repository or 'none'}")
    for path in report.folders:
        print(f"  folder: {path}")
    if report.deleted:
        print("Deleted.")
    else:
        print(f"Nothing changed. To delete: delete-site {report.slug} --apply --confirm {report.slug}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    operator = commands.add_parser("operator", help="grant or remove platform operator access")
    operator.add_argument("login", help="email or username")
    operator.add_argument("--off", action="store_true", help="remove operator access")
    deactivate = commands.add_parser("deactivate", help="block an account and end its sessions")
    deactivate.add_argument("login", help="email or username")
    create = commands.add_parser("create-user", help="create an account that logs in with its email")
    create.add_argument("email")
    password = commands.add_parser("set-password", help="set a new password and end open sessions")
    password.add_argument("login", help="email or username")
    site = commands.add_parser("create-site", help="create a new, empty site")
    site.add_argument("name")
    site.add_argument("--slug", help="its address name; defaults to one made from the name")
    member = commands.add_parser("add-member", help="give an account a role on a site")
    member.add_argument("login", help="email or username")
    member.add_argument("site", help="site slug")
    member.add_argument("--role", choices=SITE_ROLES, default="owner")
    remove = commands.add_parser("delete-site", help="delete a site, its content and its files for good")
    remove.add_argument("site", help="site slug")
    remove.add_argument("--apply", action="store_true", help="delete instead of listing what would go")
    remove.add_argument("--confirm", help="the slug again, required with --apply")
    args = parser.parse_args(argv)

    init_db()
    with SessionLocal() as db:
        try:
            if args.command == "operator":
                user = set_platform_operator(db, args.login, enabled=not args.off)
                state = "is" if user.is_platform_operator else "is no longer"
                print(f"{user.email or user.username} {state} a platform operator")
            elif args.command == "deactivate":
                user = deactivate_admin_user(db, args.login)
                print(f"Deactivated {user.email or user.username} and ended its sessions")
            elif args.command in {"create-user", "set-password"}:
                new_password, generated = _new_password()
                if args.command == "create-user":
                    user = create_admin_user(db, args.email, new_password)
                    print(f"Created {user.email}")
                else:
                    user = set_admin_password(db, args.login, new_password)
                    print(f"Set a new password for {user.email or user.username} and ended its sessions")
                if generated:
                    print(f"Generated password (shown once): {new_password}")
            elif args.command == "create-site":
                site = create_new_site(db, name=args.name, slug=args.slug)
                print(f"Created site {site.name!r} with slug {site.slug}")
            elif args.command == "delete-site":
                _print_delete(delete_site(db, args.site, apply=args.apply, confirm=args.confirm))
            else:
                add_site_member(db, args.login, args.site, role=args.role)
                print(f"{args.login} is now {args.role} of site {args.site}")
        except AdminAccessError as exc:
            print(exc, file=sys.stderr)
            return 1
        except SiteDeleteError as exc:
            print(exc, file=sys.stderr)
            return 1
        except DomainError as exc:
            print(exc.message, file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
