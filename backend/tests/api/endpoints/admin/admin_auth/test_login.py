from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models import AdminUser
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
    USER_EMAIL,
    USERNAME,
    assert_auth_unauthorized,
)
from tests.support.payloads.admin_auth import (
    SESSION_COOKIE,
    seed_admin_user,
    seed_invite,
    signup_payload,
)


def test_login_returns_user(client: TestClient, user: AdminUser) -> None:
    res = client.post(LOGIN_URL, json={"username": USERNAME, "password": PASSWORD})

    body = assert_api_success(res, resource=RESOURCE, action="login")
    logged_in = assert_admin_user_data(body["data"], with_email=False)
    assert logged_in["id"] == user.id
    assert logged_in["username"] == USERNAME
    assert logged_in["is_active"] is True


def test_login_sets_http_only_session_cookie(client: TestClient, user: AdminUser) -> None:
    res = client.post(LOGIN_URL, json={"username": USERNAME, "password": PASSWORD})

    assert res.cookies.get(SESSION_COOKIE)
    set_cookie = res.headers["set-cookie"].lower()
    assert f"{SESSION_COOKIE}=" in set_cookie
    assert "httponly" in set_cookie
    assert "path=/" in set_cookie
    assert "samesite=lax" in set_cookie


def test_login_records_last_login_at(client: TestClient, user: AdminUser) -> None:
    res = client.post(LOGIN_URL, json={"username": USERNAME, "password": PASSWORD})

    logged_in = assert_api_success(res, resource=RESOURCE, action="login")["data"]["user"]
    assert isinstance(logged_in["last_login_at"], str)


def test_login_with_email_returns_user(client: TestClient, db: Session) -> None:
    seed_admin_user(db, username=USERNAME, password=PASSWORD, email=USER_EMAIL)

    res = client.post(LOGIN_URL, json={"email": USER_EMAIL, "password": PASSWORD})

    body = assert_api_success(res, resource=RESOURCE, action="login")
    logged_in = assert_admin_user_data(body["data"], with_email=True)
    assert logged_in["email"] == USER_EMAIL
    assert res.cookies.get(SESSION_COOKIE)


def test_login_with_wrong_password_returns_401(client: TestClient, user: AdminUser) -> None:
    res = client.post(LOGIN_URL, json={"username": USERNAME, "password": "wrong-password"})

    assert_auth_unauthorized(res, "login")


def test_login_with_wrong_password_sets_no_cookie(
    client: TestClient, user: AdminUser
) -> None:
    res = client.post(LOGIN_URL, json={"username": USERNAME, "password": "wrong-password"})

    assert "set-cookie" not in res.headers


def test_login_with_unknown_username_returns_401(client: TestClient, user: AdminUser) -> None:
    res = client.post(LOGIN_URL, json={"username": "nobody", "password": PASSWORD})

    assert_auth_unauthorized(res, "login")


def test_login_with_unknown_email_returns_401(client: TestClient, user: AdminUser) -> None:
    res = client.post(LOGIN_URL, json={"email": "nobody@example.com", "password": PASSWORD})

    assert_auth_unauthorized(res, "login")


def test_login_with_malformed_email_returns_401(client: TestClient, user: AdminUser) -> None:
    res = client.post(LOGIN_URL, json={"email": "not-an-email", "password": PASSWORD})

    assert_auth_unauthorized(res, "login")


def test_login_without_username_or_email_returns_401(
    client: TestClient, user: AdminUser
) -> None:
    res = client.post(LOGIN_URL, json={"password": PASSWORD})

    assert_auth_unauthorized(res, "login")


def test_login_as_inactive_user_returns_401(client: TestClient, db: Session) -> None:
    seed_admin_user(db, username=USERNAME, password=PASSWORD, is_active=False)

    res = client.post(LOGIN_URL, json={"username": USERNAME, "password": PASSWORD})

    assert_auth_unauthorized(res, "login")


def test_auth_responses_never_include_password_hash(
    client: TestClient, db: Session
) -> None:
    user = seed_admin_user(db, username=USERNAME, password=PASSWORD, email=USER_EMAIL)
    seed_invite(db)
    responses = [
        client.post(LOGIN_URL, json={"username": USERNAME, "password": PASSWORD}),
        client.get(ME_URL),
        TestClient(app).post(SIGNUP_URL, json=signup_payload()),
    ]

    for res in responses:
        assert res.status_code == 200, res.text
        assert "password" not in res.text
        assert user.password_hash not in res.text
        assert "pbkdf2" not in res.text
