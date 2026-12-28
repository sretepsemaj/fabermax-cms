from __future__ import annotations

from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.main import app
from app.models import AdminInvite, AdminUser, SiteConfig, SiteMembership
from tests.support.api import assert_api_success
from tests.support.contracts.admin_auth import (
    assert_admin_user_data,
)
from tests.support.helpers.admin_auth import (
    LOGIN_URL,
    ME_URL,
    PASSWORD,
    RESOURCE,
    SIGNUP_URL,
    assert_signup_error,
)
from tests.support.payloads.admin_auth import (
    SESSION_COOKIE,
    SIGNUP_EMAIL,
    SIGNUP_PASSWORD,
    seed_admin_user,
    seed_invite,
    signup_payload,
)


def test_signup_with_valid_invite_returns_user(client: TestClient, db: Session) -> None:
    seed_invite(db, site_name='Signup studio')

    res = client.post(SIGNUP_URL, json=signup_payload())

    body = assert_api_success(res, resource=RESOURCE, action="signup")
    created = assert_admin_user_data(body["data"], with_email=True)
    assert created["email"] == SIGNUP_EMAIL
    assert created["username"] == SIGNUP_EMAIL
    assert created["is_active"] is True
    config = db.scalar(select(SiteConfig).join(SiteMembership, SiteMembership.site_id == SiteConfig.site_id)
                       .where(SiteMembership.admin_user_id == created['id']))
    assert config is not None and config.identity_json['page_design'] == 'picture_first'


def test_signup_sets_session_cookie(client: TestClient, db: Session) -> None:
    seed_invite(db)

    res = client.post(SIGNUP_URL, json=signup_payload())

    assert res.cookies.get(SESSION_COOKIE)
    assert "httponly" in res.headers["set-cookie"].lower()


def test_me_after_signup_returns_new_user(client: TestClient, db: Session) -> None:
    seed_invite(db)
    created = client.post(SIGNUP_URL, json=signup_payload()).json()["data"]["user"]

    res = client.get(ME_URL)

    body = assert_api_success(res, resource=RESOURCE, action="get")
    me = assert_admin_user_data(body["data"], with_email=True)
    assert me["id"] == created["id"]
    assert me["email"] == SIGNUP_EMAIL


def test_login_with_email_after_signup_succeeds(client: TestClient, db: Session) -> None:
    seed_invite(db)
    created = client.post(SIGNUP_URL, json=signup_payload()).json()["data"]["user"]

    res = TestClient(app).post(
        LOGIN_URL, json={"email": SIGNUP_EMAIL, "password": SIGNUP_PASSWORD}
    )

    body = assert_api_success(res, resource=RESOURCE, action="login")
    logged_in = assert_admin_user_data(body["data"], with_email=True)
    assert logged_in["id"] == created["id"]
    assert res.cookies.get(SESSION_COOKIE)


def test_signup_marks_invite_accepted(client: TestClient, db: Session) -> None:
    invite = seed_invite(db)

    created = client.post(SIGNUP_URL, json=signup_payload()).json()["data"]["user"]

    db.refresh(invite)
    assert invite.accepted_at is not None
    assert invite.accepted_user_id == created["id"]


def test_signup_normalizes_email_case_and_spaces(client: TestClient, db: Session) -> None:
    seed_invite(db)

    res = client.post(SIGNUP_URL, json=signup_payload(email="  SignUp@Example.COM "))

    created = assert_api_success(res, resource=RESOURCE, action="signup")["data"]["user"]
    assert created["email"] == SIGNUP_EMAIL


def test_signup_with_unknown_invite_token_returns_401(
    client: TestClient, db: Session
) -> None:
    seed_invite(db)

    res = client.post(SIGNUP_URL, json=signup_payload(invite_token="wrong-token"))

    assert_signup_error(res, "ADMIN_SIGNUP_INVITE_INVALID", 401)


def test_signup_with_expired_invite_returns_401(client: TestClient, db: Session) -> None:
    seed_invite(db, expires_in=timedelta(minutes=-1))

    res = client.post(SIGNUP_URL, json=signup_payload())

    assert_signup_error(res, "ADMIN_SIGNUP_INVITE_INVALID", 401)


def test_signup_with_revoked_invite_returns_401(client: TestClient, db: Session) -> None:
    seed_invite(db, revoked=True)

    res = client.post(SIGNUP_URL, json=signup_payload())

    assert_signup_error(res, "ADMIN_SIGNUP_INVITE_INVALID", 401)


def test_signup_reusing_accepted_invite_returns_401(client: TestClient, db: Session) -> None:
    seed_invite(db)
    first = TestClient(app).post(SIGNUP_URL, json=signup_payload())
    assert first.status_code == 200, first.text

    res = client.post(SIGNUP_URL, json=signup_payload())

    assert_signup_error(res, "ADMIN_SIGNUP_INVITE_INVALID", 401)


def test_signup_with_invite_for_other_email_returns_401(
    client: TestClient, db: Session
) -> None:
    seed_invite(db, email="mismatch@example.com")

    res = client.post(SIGNUP_URL, json=signup_payload(email="not-mismatch@example.com"))

    assert_signup_error(res, "ADMIN_SIGNUP_INVITE_INVALID", 401)


@pytest.mark.parametrize(
    "password",
    [
        pytest.param("weak", id="short"),
        pytest.param("onlylettershere", id="no-digit-or-symbol"),
        pytest.param("123456789012", id="no-letter"),
        pytest.param("a1" * 65, id="too-long"),
    ],
)
def test_signup_with_weak_password_returns_422(
    client: TestClient, db: Session, password: str
) -> None:
    seed_invite(db)

    res = client.post(SIGNUP_URL, json=signup_payload(password=password))

    assert_signup_error(res, "ADMIN_SIGNUP_WEAK_PASSWORD", 422)


def test_signup_with_weak_password_keeps_invite_usable(
    client: TestClient, db: Session
) -> None:
    seed_invite(db)
    client.post(SIGNUP_URL, json=signup_payload(password="weak"))

    res = client.post(SIGNUP_URL, json=signup_payload())

    assert_api_success(res, resource=RESOURCE, action="signup")


@pytest.mark.parametrize(
    "email",
    [
        pytest.param("", id="empty"),
        pytest.param("no-at-sign", id="no-at"),
        pytest.param("a@b@example.com", id="two-at"),
        pytest.param("has space@example.com", id="inner-space"),
        pytest.param("@example.com", id="no-local-part"),
        pytest.param("user@", id="no-domain"),
    ],
)
def test_signup_with_invalid_email_returns_422(client: TestClient, email: str) -> None:
    res = client.post(SIGNUP_URL, json=signup_payload(email=email))

    assert_signup_error(res, "ADMIN_SIGNUP_INVALID_EMAIL", 422)


def test_signup_for_existing_email_returns_409(client: TestClient, db: Session) -> None:
    seed_admin_user(db, username="duplicate", password=PASSWORD, email="duplicate@example.com")
    seed_invite(db, email="duplicate@example.com")

    res = client.post(SIGNUP_URL, json=signup_payload(email="duplicate@example.com"))

    assert_signup_error(res, "ADMIN_SIGNUP_ACCOUNT_EXISTS", 409)


def test_signup_for_existing_username_returns_409(client: TestClient, db: Session) -> None:
    seed_admin_user(db, username=SIGNUP_EMAIL, password=PASSWORD)
    seed_invite(db)

    res = client.post(SIGNUP_URL, json=signup_payload())

    assert_signup_error(res, "ADMIN_SIGNUP_ACCOUNT_EXISTS", 409)


def test_failed_signup_creates_no_user(client: TestClient, db: Session) -> None:
    seed_invite(db)

    client.post(SIGNUP_URL, json=signup_payload(invite_token="wrong-token"))

    users = db.execute(select(AdminUser).where(AdminUser.email == SIGNUP_EMAIL)).all()
    assert users == []


def test_failed_signup_sets_no_cookie(client: TestClient, db: Session) -> None:
    seed_invite(db)

    res = client.post(SIGNUP_URL, json=signup_payload(invite_token="wrong-token"))

    assert "set-cookie" not in res.headers


def test_failed_signup_keeps_invite_unaccepted(client: TestClient, db: Session) -> None:
    seed_invite(db, email="duplicate@example.com")
    seed_admin_user(db, username="duplicate", password=PASSWORD, email="duplicate@example.com")

    client.post(SIGNUP_URL, json=signup_payload(email="duplicate@example.com"))

    invite = db.execute(select(AdminInvite)).scalar_one()
    db.refresh(invite)
    assert invite.accepted_at is None
