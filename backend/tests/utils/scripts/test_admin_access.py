from __future__ import annotations

import pytest
from sqlalchemy.orm import Session

from app.models import AdminUser
from app.utils.scripts.admin_access import main
from tests.support.payloads.admin_auth import seed_admin_user


def test_operator_command_grants_access(db: Session, capsys: pytest.CaptureFixture[str]) -> None:
    user = seed_admin_user(db, username="aaron@fabermax.com", password="pw-123456", email="aaron@fabermax.com")

    assert main(["operator", "aaron@fabermax.com"]) == 0

    db.expire_all()
    assert db.get(AdminUser, user.id).is_platform_operator is True  # type: ignore[union-attr]
    assert "is a platform operator" in capsys.readouterr().out


def test_deactivate_command_reports_a_refusal(db: Session, capsys: pytest.CaptureFixture[str]) -> None:
    seed_admin_user(db, username="admin", password="pw-123456")

    assert main(["deactivate", "admin"]) == 1
    assert "last active platform operator" in capsys.readouterr().err
