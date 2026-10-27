from __future__ import annotations

import argparse
import os
import secrets
import sys
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote

from fastapi import HTTPException
from sqlalchemy import select

BACKEND_ROOT = Path(__file__).resolve().parents[3]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

if __name__ == "__main__":
    # Run by hand: the same database and keys as `make backend`. Not on
    # import, so tests never pick up local settings.
    from app.utils.scripts._env import load_local_env

    load_local_env()

from app.db import SessionLocal, init_db  # noqa: E402
from app.models import AdminInvite, Site  # noqa: E402
from app.services.auth.admin.access import SITE_ROLES  # noqa: E402
from app.services.auth.admin.invites import (  # noqa: E402
    hash_invite_token,
    normalize_email,
)
from app.services.sites.commands import RESERVED_SLUGS  # noqa: E402
from app.utils.slug import slugify  # noqa: E402
from app.utils.time import utc_now  # noqa: E402


def _env_bool(name: str, default: bool = False) -> bool:
    raw = (os.getenv(name) or "").strip().lower()
    if raw in {"1", "true", "yes", "on"}:
        return True
    if raw in {"0", "false", "no", "off"}:
        return False
    return default


def _env_int(name: str, default: int) -> int:
    raw = (os.getenv(name) or "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        raise ValueError(f"{name} must be an integer")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create an invite for CMS admin signup."
    )
    parser.add_argument(
        "--email",
        default=os.getenv("ADMIN_INVITE_EMAIL", ""),
        help="Invite email. Defaults to ADMIN_INVITE_EMAIL.",
    )
    gives = parser.add_mutually_exclusive_group(required=True)
    gives.add_argument(
        "--site-name",
        default="",
        help="Accepting creates a new site with this name, owned by the new account.",
    )
    gives.add_argument(
        "--site",
        default="",
        help="Accepting gives a role on this existing site (its slug); see --role.",
    )
    parser.add_argument(
        "--role",
        choices=SITE_ROLES,
        default="editor",
        help="Role on the --site site. Defaults to editor.",
    )
    parser.add_argument(
        "--expires-days",
        type=int,
        default=_env_int("ADMIN_INVITE_EXPIRES_DAYS", 14),
        help="Days until invite expiry. Defaults to ADMIN_INVITE_EXPIRES_DAYS or 14.",
    )
    parser.add_argument(
        "--token",
        default=os.getenv("ADMIN_INVITE_TOKEN", ""),
        help="Optional raw invite token. Defaults to ADMIN_INVITE_TOKEN.",
    )
    parser.add_argument(
        "--allow-duplicate-active",
        action="store_true",
        default=_env_bool("ADMIN_INVITE_ALLOW_DUPLICATE_ACTIVE", False),
        help="Allow creating an invite when another active invite exists for this email.",
    )
    parser.add_argument(
        "--revoke-existing-active",
        action="store_true",
        default=_env_bool("ADMIN_INVITE_REVOKE_EXISTING_ACTIVE", False),
        help="Revoke existing active invites for this email before creating the new invite.",
    )
    return parser.parse_args(argv)


def _active_invites_stmt(email: str, now: datetime):
    return select(AdminInvite).where(
        AdminInvite.email == email,
        AdminInvite.accepted_at.is_(None),
        AdminInvite.revoked_at.is_(None),
        AdminInvite.expires_at > now,
    )


def _print_success(*, email: str, expires_at: datetime, raw_token: str) -> None:
    # Relative to the app's address, cms.fabermax.com (localhost:3000 in development).
    signup_url = (
        f"/admin/signup?email={quote(email, safe='')}"
        f"&invite_token={quote(raw_token, safe='')}"
    )
    print("Created admin invite")
    print(f"email={email}")
    print(f"expires_at={expires_at.isoformat()}")
    print(f"invite_token={raw_token}")
    print(f"signup_url={signup_url}")
    print("Store this token now. It is not recoverable.", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    try:
        args = parse_args(argv)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if args.allow_duplicate_active and args.revoke_existing_active:
        print(
            "--allow-duplicate-active and --revoke-existing-active cannot be used together",
            file=sys.stderr,
        )
        return 2

    if args.expires_days <= 0:
        print("--expires-days must be positive", file=sys.stderr)
        return 2

    try:
        email = normalize_email(args.email)
    except HTTPException:
        print("ADMIN_INVITE_EMAIL or --email must be a valid email", file=sys.stderr)
        return 2

    site_name = args.site_name.strip()
    if args.site_name and not site_name:
        print("--site-name must not be blank", file=sys.stderr)
        return 2
    if site_name and slugify(site_name, fallback="site") in RESERVED_SLUGS:
        print(f"The site name {site_name!r} is reserved; choose another", file=sys.stderr)
        return 2

    raw_token = (args.token or "").strip() or secrets.token_urlsafe(48)
    token_hash = hash_invite_token(raw_token)
    now = utc_now()
    expires_at = now + timedelta(days=args.expires_days)

    init_db()

    with SessionLocal() as db:
        existing_token = db.execute(
            select(AdminInvite)
            .where(AdminInvite.invite_token_hash == token_hash)
            .limit(1)
        ).scalar_one_or_none()
        if existing_token:
            print("An invite with this token already exists", file=sys.stderr)
            return 1

        active_invites = db.execute(_active_invites_stmt(email, now)).scalars().all()
        if (
            active_invites
            and not args.allow_duplicate_active
            and not args.revoke_existing_active
        ):
            print(
                f"Active invite already exists for {email}; use "
                "--revoke-existing-active or --allow-duplicate-active",
                file=sys.stderr,
            )
            return 1

        if active_invites and args.revoke_existing_active:
            for invite in active_invites:
                invite.revoked_at = now

        site_id, site_role = None, None
        if args.site:
            site = db.execute(select(Site).where(Site.slug == args.site.strip().lower())).scalar_one_or_none()
            if site is None:
                print(f"No site with slug {args.site!r}", file=sys.stderr)
                return 1
            site_id, site_role = site.id, args.role

        invite = AdminInvite(
            email=email,
            invite_token_hash=token_hash,
            expires_at=expires_at,
            site_name=site_name or None,
            site_id=site_id,
            site_role=site_role,
        )
        db.add(invite)
        db.commit()

    _print_success(email=email, expires_at=expires_at, raw_token=raw_token)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
