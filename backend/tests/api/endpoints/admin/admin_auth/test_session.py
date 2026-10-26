from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.main import app
from app.models import AdminSession, AdminUser
from tests.support.api import assert_api_success
from tests.support.contracts.admin_auth import (
    assert_admin_user_data,
    assert_logout_data,
)
from tests.support.helpers.admin_auth import (
    LOGOUT_URL,
    ME_URL,
    RESOURCE,
    USERNAME,
    assert_auth_unauthorized,
    client_with_session,
    login_user,
)
from tests.support.payloads.admin_auth import (
    SESSION_COOKIE,
)


def test_me_returns_logged_in_user(client: TestClient, user: AdminUser) -> None:
    login_user(client)

    res = client.get(ME_URL)

    body = assert_api_success(res, resource=RESOURCE, action="get")
    me = assert_admin_user_data(body["data"], with_email=False)
    assert me["id"] == user.id
    assert me["username"] == USERNAME
    assert me["is_active"] is True


def test_me_without_session_returns_401(client: TestClient) -> None:
    res = client.get(ME_URL)

    assert_auth_unauthorized(res, "get")


def test_me_with_unknown_session_token_returns_401(client: TestClient) -> None:
    res = client_with_session("not-a-real-session-token").get(ME_URL)

    assert_auth_unauthorized(res, "get")


def test_me_with_expired_session_returns_401(
    client: TestClient, db: Session, user: AdminUser
) -> None:
    login_user(client)
    db.execute(update(AdminSession).values(expires_at=AdminSession.created_at))
    db.commit()

    res = client.get(ME_URL)

    assert_auth_unauthorized(res, "get")


def test_me_after_user_is_deactivated_returns_401(
    client: TestClient, db: Session, user: AdminUser
) -> None:
    login_user(client)
    db.execute(update(AdminUser).where(AdminUser.id == user.id).values(is_active=False))
    db.commit()

    res = client.get(ME_URL)

    assert_auth_unauthorized(res, "get")


def test_logout_returns_logged_out(client: TestClient, user: AdminUser) -> None:
    login_user(client)

    res = client.post(LOGOUT_URL)

    body = assert_api_success(res, resource=RESOURCE, action="logout")
    assert_logout_data(body["data"])


def test_logout_clears_session_cookie(client: TestClient, user: AdminUser) -> None:
    login_user(client)

    client.post(LOGOUT_URL)

    assert client.cookies.get(SESSION_COOKIE) is None


def test_me_after_logout_returns_401(client: TestClient, user: AdminUser) -> None:
    login_user(client)
    client.post(LOGOUT_URL)

    res = client.get(ME_URL)

    assert_auth_unauthorized(res, "get")


def test_logout_revokes_session_token_server_side(
    client: TestClient, user: AdminUser
) -> None:
    token = login_user(client)
    client.post(LOGOUT_URL)

    # Replay the old cookie: the server must refuse it, not just the browser drop it.
    res = client_with_session(token).get(ME_URL)

    assert_auth_unauthorized(res, "get")


def test_logout_leaves_other_sessions_active(client: TestClient, user: AdminUser) -> None:
    other_token = login_user(TestClient(app))
    login_user(client)
    client.post(LOGOUT_URL)

    res = client_with_session(other_token).get(ME_URL)

    assert_api_success(res, resource=RESOURCE, action="get")


def test_logout_without_session_succeeds(client: TestClient) -> None:
    res = client.post(LOGOUT_URL)

    body = assert_api_success(res, resource=RESOURCE, action="logout")
    assert_logout_data(body["data"])
