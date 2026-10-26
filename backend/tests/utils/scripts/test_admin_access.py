from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AdminUser, Site
from app.services.site_config.queries import get_site_config
from app.services.sites.context import use_site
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


def test_create_user_generates_a_password_and_shows_it_once(
    client: TestClient, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, fresh_db: None
) -> None:
    monkeypatch.delenv("ADMIN_NEW_PASSWORD", raising=False)

    assert main(["create-user", "wendy@wendyfostercreative.com"]) == 0

    out = capsys.readouterr().out
    password = out.split("Generated password (shown once): ")[1].strip()
    res = client.post("/api/admin/v1/auth/login", json={"email": "wendy@wendyfostercreative.com", "password": password})
    assert res.status_code == 200


def test_generated_password_always_meets_the_signup_rules(
    client: TestClient, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, fresh_db: None
) -> None:
    # A letters-only draw breaks the rule "a number or symbol"; it is drawn again.
    draws = iter(["onlylettershere", "letters-and-1-number"])
    monkeypatch.setattr("app.utils.scripts.admin_access.secrets.token_urlsafe", lambda _n: next(draws))
    monkeypatch.delenv("ADMIN_NEW_PASSWORD", raising=False)

    assert main(["create-user", "wendy@wendyfostercreative.com"]) == 0

    password = capsys.readouterr().out.split("Generated password (shown once): ")[1].strip()
    assert password == "letters-and-1-number"


def test_set_password_uses_the_supplied_environment_password(
    db: Session, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    seed_admin_user(db, username="wendy@wendyfostercreative.com", password="old-password-1", email="wendy@wendyfostercreative.com")
    monkeypatch.setenv("ADMIN_NEW_PASSWORD", "supplied-password-9")

    assert main(["set-password", "wendy@wendyfostercreative.com"]) == 0

    assert "Generated password" not in capsys.readouterr().out


def test_create_site_command_creates_a_named_site(db: Session, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["create-site", "FaberMax"]) == 0

    site = db.execute(select(Site).where(Site.slug == "fabermax")).scalar_one()
    with use_site(site.id):
        assert get_site_config(db).identity.site_name == "FaberMax"
    assert "Created site 'FaberMax' with slug fabermax" in capsys.readouterr().out


def test_create_site_command_refuses_a_reserved_name(db: Session, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["create-site", "Admin"]) == 1

    assert "reserved" in capsys.readouterr().err
    assert db.execute(select(Site.id)).first() is None
