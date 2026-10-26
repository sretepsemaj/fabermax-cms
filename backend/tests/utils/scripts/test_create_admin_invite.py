from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AdminInvite
from app.services.sites.commands import create_site
from app.utils.scripts.create_admin_invite import main
from tests.support.helpers.admin_auth import SIGNUP_URL


def _token(out: str) -> str:
    return next(line.split("=", 1)[1] for line in out.splitlines() if line.startswith("invite_token="))


def test_invite_for_a_new_site_signs_up_its_owner(
    client: TestClient, db: Session, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["--email", "new@example.com", "--site-name", "Northline Electric"]) == 0
    token = _token(capsys.readouterr().out)

    res = client.post(
        SIGNUP_URL, json={"email": "new@example.com", "password": "long-password-1", "invite_token": token}
    )

    assert res.status_code == 200, res.text
    sites = client.get("/api/admin/v1/auth/sites").json()["data"]["items"]
    assert [(site["slug"], site["role"]) for site in sites] == [("northline-electric", "owner")]


def test_invite_to_an_existing_site_stores_its_role(db: Session) -> None:
    site = create_site(db, name="Wendy Foster Creative")

    assert main(["--email", "helper@example.com", "--site", site.slug, "--role", "editor"]) == 0

    invite = db.execute(select(AdminInvite)).scalar_one()
    assert (invite.site_id, invite.site_role, invite.site_name) == (site.id, "editor", None)


def test_invite_must_say_what_it_gives(capsys: pytest.CaptureFixture[str], fresh_db: None) -> None:
    with pytest.raises(SystemExit):
        main(["--email", "new@example.com"])


def test_invite_with_a_reserved_site_name_is_refused(
    db: Session, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["--email", "new@example.com", "--site-name", "API"]) == 2

    assert "reserved" in capsys.readouterr().err
    assert db.execute(select(AdminInvite.id)).first() is None


def test_invite_to_an_unknown_site_is_refused(db: Session, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--email", "new@example.com", "--site", "nobody"]) == 1

    assert "No site" in capsys.readouterr().err
