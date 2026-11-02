from __future__ import annotations

from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.main import app
from app.models import AdminInvite, AdminUser
from app.services.errors import DomainError
from app.services.sites.demo_link import (
    DEMO_COOKIE,
    create_demo_invite,
    demo_link_opens,
)
from app.utils.time import utc_now
from tests.support.helpers.sites import TwoSiteOwners, add_site_user, on_site

PUBLIC_READ = "/api/public/v1/site-config"


@pytest.fixture
def operator(db: Session) -> AdminUser:
    return add_site_user(db, "ops@fabermax.com", operator=True)


def _demo(db: Session, sites: TwoSiteOwners) -> None:
    sites.customer.site.stage = "demo"
    db.commit()


def _visitor(sites: TwoSiteOwners, token: str | None) -> TestClient:
    client = TestClient(app, headers=on_site(sites.customer.site))
    if token:
        client.cookies.set(DEMO_COOKIE, token)
    return client


def test_a_demo_link_lets_a_visitor_read_the_demo_site(sites: TwoSiteOwners, db: Session, operator: AdminUser) -> None:
    _demo(db, sites)
    invite = create_demo_invite(db, operator, sites.customer.site.slug, "Owner@Example.com")

    assert _visitor(sites, invite.token).get(PUBLIC_READ).status_code == 200


def test_without_a_demo_link_a_visitor_must_log_in(sites: TwoSiteOwners, db: Session) -> None:
    _demo(db, sites)

    assert _visitor(sites, None).get(PUBLIC_READ).status_code == 401


def test_a_demo_link_stops_when_the_site_is_no_longer_a_demo(sites: TwoSiteOwners, db: Session, operator: AdminUser) -> None:
    _demo(db, sites)
    invite = create_demo_invite(db, operator, sites.customer.site.slug, "owner@example.com")
    sites.customer.site.stage = "said_no"
    db.commit()

    assert demo_link_opens(db, invite.token, sites.customer.site) is False


def test_a_demo_link_opens_only_its_own_site(sites: TwoSiteOwners, db: Session, operator: AdminUser) -> None:
    _demo(db, sites)
    sites.landing.site.stage = "demo"
    db.commit()
    invite = create_demo_invite(db, operator, sites.customer.site.slug, "owner@example.com")

    assert demo_link_opens(db, invite.token, sites.landing.site) is False


def test_an_expired_demo_link_stops(sites: TwoSiteOwners, db: Session, operator: AdminUser) -> None:
    _demo(db, sites)
    invite = create_demo_invite(db, operator, sites.customer.site.slug, "owner@example.com")
    db.execute(select(AdminInvite)).scalar_one().expires_at = utc_now() - timedelta(minutes=1)
    db.commit()

    assert demo_link_opens(db, invite.token, sites.customer.site) is False


def test_a_new_link_for_the_same_email_replaces_the_old_one(sites: TwoSiteOwners, db: Session, operator: AdminUser) -> None:
    _demo(db, sites)
    first = create_demo_invite(db, operator, sites.customer.site.slug, "owner@example.com")
    second = create_demo_invite(db, operator, sites.customer.site.slug, "owner@example.com")

    assert demo_link_opens(db, first.token, sites.customer.site) is False
    assert demo_link_opens(db, second.token, sites.customer.site) is True


def test_a_demo_link_signs_up_as_an_editor_of_the_site(sites: TwoSiteOwners, db: Session, operator: AdminUser) -> None:
    _demo(db, sites)
    create_demo_invite(db, operator, sites.customer.site.slug, "owner@example.com")

    invite = db.execute(select(AdminInvite)).scalar_one()
    assert (invite.email, invite.site_id, invite.site_role) == ("owner@example.com", sites.customer.site.id, "editor")


def test_a_demo_link_needs_a_demo_site(sites: TwoSiteOwners, db: Session, operator: AdminUser) -> None:
    with pytest.raises(DomainError) as error:
        create_demo_invite(db, operator, sites.customer.site.slug, "owner@example.com")

    assert error.value.code == "SITE_NOT_A_DEMO"
