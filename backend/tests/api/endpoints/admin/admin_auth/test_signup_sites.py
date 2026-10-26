from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.main import app
from app.models import AdminInvite, AdminUser, Site, SiteMembership
from app.services.sites.commands import create_site
from tests.support.api import assert_api_success
from tests.support.helpers.admin_auth import RESOURCE, SIGNUP_URL, assert_signup_error
from tests.support.payloads.admin_auth import SIGNUP_EMAIL, seed_invite, signup_payload

# Signup is by invite; the invite says what the new account gets.


def _memberships(db: Session) -> list[tuple[str, str]]:
    rows = db.execute(
        select(Site.slug, SiteMembership.role)
        .join(SiteMembership, SiteMembership.site_id == Site.id)
        .join(AdminUser, AdminUser.id == SiteMembership.admin_user_id)
        .where(AdminUser.email == SIGNUP_EMAIL)
    ).all()
    return [(slug, role) for slug, role in rows]


def test_invite_with_a_site_name_creates_the_site_owned_by_the_new_account(
    client: TestClient, db: Session
) -> None:
    create_site(db, name="FaberMax")
    seed_invite(db, site_name="Northline Electric")

    res = client.post(SIGNUP_URL, json=signup_payload())

    assert_api_success(res, resource=RESOURCE, action="signup")
    assert _memberships(db) == [("northline-electric", "owner")]


def test_the_new_site_opens_for_its_owner_with_its_own_name(client: TestClient, db: Session) -> None:
    create_site(db, name="FaberMax")
    seed_invite(db, site_name="Northline Electric")
    client.post(SIGNUP_URL, json=signup_payload())
    on_site = {"X-Forwarded-Host": "northline-electric.localhost:3000"}

    config = client.get("/api/admin/v1/site-config", headers=on_site)
    landing = client.get("/api/admin/v1/pages")

    identity = assert_api_success(config, resource="admin.site_config", action="get")["data"]["identity"]
    assert identity["site_name"] == "Northline Electric"
    assert landing.status_code == 404, "the new owner must not open the default site"


def test_invite_to_an_existing_site_gives_its_role(client: TestClient, db: Session) -> None:
    site = create_site(db, name="Wendy Foster Creative")
    seed_invite(db, site_id=site.id, site_role="editor")

    res = client.post(SIGNUP_URL, json=signup_payload())

    assert_api_success(res, resource=RESOURCE, action="signup")
    assert _memberships(db) == [("wendy-foster-creative", "editor")]


def test_invite_from_before_sites_gives_an_account_without_a_site(client: TestClient, db: Session) -> None:
    seed_invite(db)

    client.post(SIGNUP_URL, json=signup_payload())

    assert _memberships(db) == []


def test_invite_with_a_reserved_site_name_creates_nothing(db: Session) -> None:
    invite = seed_invite(db, site_name="Admin")
    client = TestClient(app)

    res = client.post(SIGNUP_URL, json=signup_payload())

    assert_signup_error(res, "SITE_SLUG_RESERVED", 422)
    db.expire_all()
    assert db.execute(select(AdminUser).where(AdminUser.email == SIGNUP_EMAIL)).first() is None
    stored = db.get(AdminInvite, invite.id)
    assert stored is not None and stored.accepted_at is None
    assert db.execute(select(Site.id)).first() is None
