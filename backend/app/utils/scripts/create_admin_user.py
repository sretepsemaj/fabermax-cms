from __future__ import annotations

import base64
import hashlib
import os
import secrets
import sys
from pathlib import Path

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
from app.models import AdminUser  # noqa: E402


def _pbkdf2_sha256_hash(password: str, salt: bytes, iterations: int) -> str:
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return base64.urlsafe_b64encode(dk).decode("utf-8").rstrip("=")


def make_password_hash(password: str, iterations: int = 390000) -> str:
    salt = secrets.token_bytes(16)
    salt_b64 = base64.urlsafe_b64encode(salt).decode("utf-8").rstrip("=")
    hash_b64 = _pbkdf2_sha256_hash(password, salt=salt, iterations=iterations)
    return f"pbkdf2_sha256${iterations}${salt_b64}${hash_b64}"


def main() -> int:
    username = (os.getenv("ADMIN_USERNAME") or "").strip() or (
        sys.argv[1].strip() if len(sys.argv) > 1 else "admin"
    )
    password = (os.getenv("ADMIN_PASSWORD") or "").strip() or (
        sys.argv[2] if len(sys.argv) > 2 else ""
    )
    if not password:
        print("ADMIN_PASSWORD or password CLI argument is required", file=sys.stderr)
        return 2

    init_db()

    with SessionLocal() as db:
        # Only a brand-new installation gets an account from here. Existing
        # accounts are managed with admin_access.py; this runs on every
        # backend start, so it must never change one, least of all reactivate
        # one that was deactivated on purpose.
        if db.execute(select(AdminUser.id).limit(1)).first() is not None:
            print("Accounts already exist; none created or changed")
            return 0

        # The first account runs the installation: without operator access it
        # could not open any site.
        user = AdminUser(
            username=username,
            password_hash=make_password_hash(password),
            is_active=True,
            is_platform_operator=True,
        )
        db.add(user)
        db.commit()
        print(f"Created the first account, a platform operator: {username}")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
