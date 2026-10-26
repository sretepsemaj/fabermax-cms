from __future__ import annotations

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AdminUser
from app.services.auth._passwords import verify_password
from app.utils.scripts.create_admin_user import main
from tests.support.payloads.admin_auth import seed_admin_user


@pytest.fixture(autouse=True)
def _admin_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ADMIN_USERNAME", "admin")
    monkeypatch.setenv("ADMIN_PASSWORD", "bootstrap-password-1")
    monkeypatch.setattr("sys.argv", ["create_admin_user.py"])


def test_a_new_installation_gets_a_first_operator_account(db: Session) -> None:
    assert main() == 0

    user = db.execute(select(AdminUser)).scalar_one()
    assert (user.username, user.is_active, user.is_platform_operator) == ("admin", True, True)
    assert verify_password("bootstrap-password-1", user.password_hash)


def test_a_deactivated_account_stays_deactivated_with_its_password(
    db: Session, capsys: pytest.CaptureFixture[str]
) -> None:
    user = seed_admin_user(db, username="admin", password="old-password-1")
    user.is_active = False
    db.commit()

    assert main() == 0

    db.expire_all()
    stored = db.get(AdminUser, user.id)
    assert stored is not None and stored.is_active is False
    assert verify_password("old-password-1", stored.password_hash)
    assert "none created or changed" in capsys.readouterr().out


def test_nothing_is_created_once_any_account_exists(db: Session) -> None:
    seed_admin_user(db, username="wendy@example.com", password="pw-123456789")

    assert main() == 0

    assert [u.username for u in db.execute(select(AdminUser)).scalars()] == ["wendy@example.com"]
