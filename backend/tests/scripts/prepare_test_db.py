from __future__ import annotations

import argparse
import os
import shutil
import sys
from datetime import UTC
from pathlib import Path

# From backend, run:
# python3 tests/scripts/prepare_test_db.py --reset

BACKEND_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TEST_DATA_DIR = BACKEND_ROOT / "data" / "test"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create an isolated backend test database and seed a test admin."
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Delete the existing test database before recreating it.",
    )
    parser.add_argument(
        "--data-dir",
        default=os.getenv("TEST_DATA_DIR", str(DEFAULT_TEST_DATA_DIR)),
        help="Directory for generated test runtime data.",
    )
    parser.add_argument(
        "--db-path",
        default=os.getenv("TEST_DB_PATH"),
        help="SQLite database path. Defaults to <data-dir>/test.db.",
    )
    parser.add_argument(
        "--admin-username",
        default=os.getenv("ADMIN_USERNAME", "admin"),
        help="Admin username to seed in the test database.",
    )
    parser.add_argument(
        "--admin-password",
        default=os.getenv("ADMIN_PASSWORD", "test-password"),
        help="Admin password to seed in the test database.",
    )
    parser.add_argument(
        "--signup-email",
        default=os.getenv("SIGNUP_EMAIL", "signup@example.com"),
        help="Signup test email to seed an invite for.",
    )
    parser.add_argument(
        "--signup-password",
        default=os.getenv("SIGNUP_PASSWORD", "test-signup-password1"),
        help="Signup test password used by signup flow tests.",
    )
    parser.add_argument(
        "--signup-invite-token",
        default=os.getenv("SIGNUP_INVITE_TOKEN", "test-signup-invite-token"),
        help="Signup test invite token to seed.",
    )
    return parser.parse_args()


def configure_test_env(data_dir: Path, db_path: Path) -> None:
    os.environ["DATA_DIR"] = str(data_dir)
    os.environ["DB_PATH"] = str(db_path)
    os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"

    if str(BACKEND_ROOT) not in sys.path:
        sys.path.insert(0, str(BACKEND_ROOT))


def seed_invite_fixtures(
    *,
    signup_email: str,
    signup_password: str,
    signup_invite_token: str,
) -> None:
    from datetime import datetime, timedelta

    from sqlalchemy import delete, select

    from app.db import SessionLocal, init_db
    from app.models import AdminInvite, AdminUser
    from app.services.auth.admin.invites import hash_invite_token, normalize_email
    from app.utils.scripts.create_admin_user import make_password_hash

    init_db()

    now = datetime.now(UTC).replace(tzinfo=None)
    expires_at = now + timedelta(days=14)
    fixtures = [
        (signup_email, signup_invite_token),
        ("mismatch@example.com", "test-mismatch-token"),
        ("duplicate@example.com", "test-duplicate-token"),
        ("weak@example.com", "test-weak-token"),
        ("reuse@example.com", "test-reuse-token"),
    ]
    fixture_emails = [normalize_email(email) for email, _token in fixtures]

    with SessionLocal() as db:
        db.execute(delete(AdminInvite).where(AdminInvite.email.in_(fixture_emails)))

        db.execute(
            delete(AdminUser).where(
                AdminUser.username.in_(
                    [
                        normalize_email(signup_email),
                        normalize_email("weak@example.com"),
                        normalize_email("reuse@example.com"),
                    ]
                )
            )
        )

        duplicate_email = normalize_email("duplicate@example.com")
        duplicate_user = db.execute(
            select(AdminUser).where(AdminUser.username == duplicate_email)
        ).scalar_one_or_none()
        if duplicate_user:
            duplicate_user.email = duplicate_email
            duplicate_user.password_hash = make_password_hash(signup_password)
            duplicate_user.is_active = True
        else:
            db.add(
                AdminUser(
                    username=duplicate_email,
                    email=duplicate_email,
                    password_hash=make_password_hash(signup_password),
                    is_active=True,
                )
            )

        for email, token in fixtures:
            db.add(
                AdminInvite(
                    email=normalize_email(email),
                    invite_token_hash=hash_invite_token(token),
                    expires_at=expires_at,
                )
            )

        db.commit()


def seed_admin(username: str, password: str) -> str:
    from sqlalchemy import select

    from app.db import SessionLocal, init_db
    from app.models import AdminUser
    from app.utils.scripts.create_admin_user import make_password_hash

    init_db()

    with SessionLocal() as db:
        existing = db.execute(
            select(AdminUser).where(AdminUser.username == username)
        ).scalar_one_or_none()
        if existing:
            existing.password_hash = make_password_hash(password)
            existing.is_active = True
            db.commit()
            return "Updated"

        user = AdminUser(
            username=username,
            password_hash=make_password_hash(password),
            is_active=True,
        )
        db.add(user)
        db.commit()
        return "Created"


def main() -> int:
    args = parse_args()

    data_dir = Path(args.data_dir).expanduser().resolve()
    db_path = Path(args.db_path or data_dir / "test.db").expanduser().resolve()

    if not args.admin_username.strip():
        print("admin username is required", file=sys.stderr)
        return 2
    if not args.admin_password:
        print("admin password is required", file=sys.stderr)
        return 2

    data_dir.mkdir(parents=True, exist_ok=True)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if args.reset:
        if db_path.exists():
            db_path.unlink()
        media_dir = data_dir / "media"
        if media_dir.exists():
            shutil.rmtree(media_dir)

    configure_test_env(data_dir=data_dir, db_path=db_path)
    action = seed_admin(
        username=args.admin_username.strip(),
        password=args.admin_password,
    )
    seed_invite_fixtures(
        signup_email=args.signup_email,
        signup_password=args.signup_password,
        signup_invite_token=args.signup_invite_token,
    )

    print(f"Prepared backend test database: {db_path}")
    print(f"DATA_DIR={data_dir}")
    print(f"DB_PATH={db_path}")
    print(f"DATABASE_URL=sqlite:///{db_path}")
    print(f"{action} test admin user: {args.admin_username.strip()}")
    if args.admin_password == "password" and not os.getenv("ADMIN_PASSWORD"):
        print("Default test admin password: password")
    else:
        print("Test admin password: supplied by env or CLI")
    print(f"Seeded signup invite: {args.signup_email.strip()}")
    print("Seeded signup invite token: supplied by env or CLI")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
