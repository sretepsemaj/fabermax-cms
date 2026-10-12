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
        existing = db.execute(
            select(AdminUser).where(AdminUser.username == username)
        ).scalar_one_or_none()
        if existing:
            existing.password_hash = make_password_hash(password)
            existing.is_active = True
            db.commit()
            print(f"Updated admin user: {username}")
            return 0

        user = AdminUser(
            username=username,
            password_hash=make_password_hash(password),
            is_active=True,
        )
        db.add(user)
        db.commit()
        print(f"Created admin user: {username}")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
