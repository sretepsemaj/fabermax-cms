from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AdminSession
from app.services.auth.admin.access import (
    AdminAccessError,
    add_site_member,
    create_admin_user,
    deactivate_admin_user,
    set_admin_password,
    set_platform_operator,
)
from app.services.sites.commands import create_site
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


def test_created_user_logs_in_with_its_email(client: TestClient, db: Session) -> None:
    create_admin_user(db, " Wendy@WendyFosterCreative.com ", PASSWORD)

    res = client.post("/api/admin/v1/auth/login", json={"email": "wendy@wendyfostercreative.com", "password": PASSWORD})

    assert res.status_code == 200, res.text
    assert res.json()["data"]["user"]["email"] == "wendy@wendyfostercreative.com"


def test_creating_an_existing_user_is_refused(db: Session) -> None:
    create_admin_user(db, "wendy@wendyfostercreative.com", PASSWORD)

    with pytest.raises(AdminAccessError, match="already exists"):
        create_admin_user(db, "wendy@wendyfostercreative.com", PASSWORD)


def test_weak_password_is_refused(db: Session) -> None:
    with pytest.raises(AdminAccessError, match="requirements"):
        create_admin_user(db, "wendy@wendyfostercreative.com", "short")


def test_new_password_works_and_ends_old_sessions(client: TestClient, db: Session) -> None:
    create_admin_user(db, "wendy@wendyfostercreative.com", PASSWORD)
    client.post("/api/admin/v1/auth/login", json={"email": "wendy@wendyfostercreative.com", "password": PASSWORD})

    set_admin_password(db, "wendy@wendyfostercreative.com", "a-brand-new-password-2")

    assert client.get("/api/admin/v1/auth/me").status_code == 401
    old = client.post("/api/admin/v1/auth/login", json={"email": "wendy@wendyfostercreative.com", "password": PASSWORD})
    new = client.post("/api/admin/v1/auth/login", json={"email": "wendy@wendyfostercreative.com", "password": "a-brand-new-password-2"})
    assert (old.status_code, new.status_code) == (401, 200)


def test_site_owner_membership_is_created_then_updated(db: Session) -> None:
    site = create_site(db, name="Wendy Foster Creative")
    create_admin_user(db, "wendy@wendyfostercreative.com", PASSWORD)

    first = add_site_member(db, "wendy@wendyfostercreative.com", site.slug)
    second = add_site_member(db, "wendy@wendyfostercreative.com", site.slug, role="editor")

    assert first.id == second.id
    assert (second.site_id, second.role) == (site.id, "editor")


def test_membership_for_unknown_site_or_role_is_refused(db: Session) -> None:
    create_admin_user(db, "wendy@wendyfostercreative.com", PASSWORD)

    with pytest.raises(AdminAccessError, match="No site"):
        add_site_member(db, "wendy@wendyfostercreative.com", "missing")
    with pytest.raises(AdminAccessError, match="Role must be"):
        add_site_member(db, "wendy@wendyfostercreative.com", "missing", role="admin")
