from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AdminSession
from app.services.auth.admin.access import (
    AdminAccessError,
    deactivate_admin_user,
    set_platform_operator,
)
from tests.support.payloads.admin_auth import seed_admin_user

PASSWORD = "operator-password-1"


def _seed(db: Session, username: str, email: str | None = None):
    return seed_admin_user(db, username=username, password=PASSWORD, email=email)


def test_operator_can_be_found_by_email_or_username(db: Session) -> None:
    _seed(db, "aaron@fabermax.com", "aaron@fabermax.com")
    _seed(db, "admin")

    assert set_platform_operator(db, "AARON@fabermax.com").is_platform_operator is True
    assert set_platform_operator(db, "admin").is_platform_operator is True


def test_unknown_login_is_refused(db: Session) -> None:
    with pytest.raises(AdminAccessError, match="No admin user"):
        set_platform_operator(db, "nobody@example.com")


def test_deactivation_is_refused_without_another_active_operator(db: Session) -> None:
    _seed(db, "admin")

    with pytest.raises(AdminAccessError, match="last active platform operator"):
        deactivate_admin_user(db, "admin")


def test_last_operator_cannot_be_removed(db: Session) -> None:
    _seed(db, "aaron@fabermax.com", "aaron@fabermax.com")
    set_platform_operator(db, "aaron@fabermax.com")

    with pytest.raises(AdminAccessError):
        set_platform_operator(db, "aaron@fabermax.com", enabled=False)


def test_deactivated_account_cannot_log_in_and_loses_its_sessions(
    client: TestClient, db: Session
) -> None:
    _seed(db, "aaron@fabermax.com", "aaron@fabermax.com")
    set_platform_operator(db, "aaron@fabermax.com")
    admin = _seed(db, "admin")
    assert client.post("/api/admin/v1/auth/login", json={"username": "admin", "password": PASSWORD}).status_code == 200
    assert client.get("/api/admin/v1/auth/me").status_code == 200

    deactivate_admin_user(db, "admin")

    assert client.get("/api/admin/v1/auth/me").status_code == 401
    assert client.post("/api/admin/v1/auth/login", json={"username": "admin", "password": PASSWORD}).status_code == 401
    db.expire_all()
    sessions = db.execute(select(AdminSession).where(AdminSession.user_id == admin.id)).scalars().all()
    assert sessions and all(s.revoked_at is not None for s in sessions)
