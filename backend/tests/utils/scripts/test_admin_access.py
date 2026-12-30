from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AdminUser, Site, SiteDomain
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


def _two_sites(db: Session, tmp_path, monkeypatch: pytest.MonkeyPatch) -> Site:
    # The first site stays; the second is the one deleted.
    assert main(["create-site", "First"]) == 0
    assert main(["create-site", "Old Classic"]) == 0
    old = db.execute(select(Site).where(Site.slug == "old-classic")).scalar_one()
    db.add(SiteDomain(site_id=old.id, hostname="old.example.test"))
    db.commit()
    monkeypatch.setattr("app.services.sites.delete.site_media_root", lambda public_id: tmp_path / "media" / public_id)
    monkeypatch.setattr("app.services.sites.delete.EXPORT_ROOT", tmp_path / "exports")
    monkeypatch.setenv("FABERMAX_DEPLOY_KEY_ROOT", str(tmp_path / "keys"))
    (tmp_path / "media" / old.public_id / "images").mkdir(parents=True)
    (tmp_path / "media" / old.public_id / "images" / "a.webp").write_bytes(b"x")
    return old


def test_delete_site_lists_what_would_go_and_changes_nothing(
    db: Session, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, tmp_path
) -> None:
    old = _two_sites(db, tmp_path, monkeypatch)
    capsys.readouterr()

    assert main(["delete-site", "old-classic"]) == 0
    out = capsys.readouterr().out
    assert "Site 'Old Classic' (slug old-classic)" in out
    assert "old.example.test" in out
    assert str(tmp_path / "media" / old.public_id) in out
    assert "Nothing changed" in out
    db.expire_all()
    assert db.get(Site, old.id) is not None
    assert (tmp_path / "media" / old.public_id / "images" / "a.webp").exists()

    assert main(["delete-site", "old-classic", "--apply"]) == 1
    assert "--confirm old-classic" in capsys.readouterr().err
    assert main(["delete-site", "old-classic", "--apply", "--confirm", "first"]) == 1
    db.expire_all()
    assert db.get(Site, old.id) is not None


def test_delete_site_removes_rows_and_files_and_leaves_other_sites(
    db: Session, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, tmp_path
) -> None:
    old = _two_sites(db, tmp_path, monkeypatch)
    old_id, old_public_id = old.id, old.public_id
    first_id = db.execute(select(Site.id).where(Site.slug == "first")).scalar_one()

    assert main(["delete-site", "old-classic", "--apply", "--confirm", "old-classic"]) == 0

    assert "Deleted." in capsys.readouterr().out
    db.expire_all()
    assert db.get(Site, old_id) is None
    assert db.execute(select(SiteDomain).where(SiteDomain.site_id == old_id)).first() is None
    assert not (tmp_path / "media" / old_public_id).exists()
    assert db.get(Site, first_id) is not None
    with use_site(first_id):
        assert get_site_config(db).identity.site_name == "First"


def test_delete_site_deletes_the_original_site_and_leaves_the_next(
    db: Session, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, tmp_path
) -> None:
    old = _two_sites(db, tmp_path, monkeypatch)
    first = db.execute(select(Site).where(Site.slug == "first")).scalar_one()
    first_id = first.id
    (tmp_path / "media" / first.public_id / "images").mkdir(parents=True)
    capsys.readouterr()

    assert main(["delete-site", "first"]) == 0
    assert "Nothing changed" in capsys.readouterr().out
    assert main(["delete-site", "first", "--apply", "--confirm", "first"]) == 0
    assert "Deleted." in capsys.readouterr().out
    db.expire_all()
    assert db.get(Site, first_id) is None
    assert db.get(Site, old.id) is not None and (tmp_path / "media" / old.public_id / "images" / "a.webp").exists()


def test_delete_site_refuses_unknown_slugs(db: Session, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["delete-site", "missing"]) == 1
    assert "No site with slug 'missing'" in capsys.readouterr().err
