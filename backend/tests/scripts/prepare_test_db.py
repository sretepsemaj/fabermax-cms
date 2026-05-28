from __future__ import annotations

import argparse
import os
import shutil
import sys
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
    return parser.parse_args()


def configure_test_env(data_dir: Path, db_path: Path) -> None:
    os.environ["DATA_DIR"] = str(data_dir)
    os.environ["DB_PATH"] = str(db_path)
    os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"

    if str(BACKEND_ROOT) not in sys.path:
        sys.path.insert(0, str(BACKEND_ROOT))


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

    print(f"Prepared backend test database: {db_path}")
    print(f"DATA_DIR={data_dir}")
    print(f"DB_PATH={db_path}")
    print(f"DATABASE_URL=sqlite:///{db_path}")
    print(f"{action} test admin user: {args.admin_username.strip()}")
    if args.admin_password == "password" and not os.getenv("ADMIN_PASSWORD"):
        print("Default test admin password: password")
    else:
        print("Test admin password: supplied by env or CLI")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
