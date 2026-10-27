from __future__ import annotations

from fastapi.testclient import TestClient
from httpx import Response

from app.main import app
from tests.support.api import assert_api_error
from tests.support.payloads.admin_auth import AUTH_URL, SESSION_COOKIE

RESOURCE = "admin.auth"
LOGIN_URL = f"{AUTH_URL}/login"
SIGNUP_URL = f"{AUTH_URL}/signup"
LOGOUT_URL = f"{AUTH_URL}/logout"
ME_URL = f"{AUTH_URL}/me"

USERNAME = "editor"
PASSWORD = "editor-password-1"
USER_EMAIL = "editor@example.com"


def login_user(client: TestClient) -> str:
    res = client.post(LOGIN_URL, json={"username": USERNAME, "password": PASSWORD})
    assert res.status_code == 200, res.text
    token = res.cookies.get(SESSION_COOKIE)
    assert token, "login must set the session cookie"
    return token


def client_with_session(token: str) -> TestClient:
    return TestClient(app, cookies={SESSION_COOKIE: token})


def assert_auth_unauthorized(res: Response, action: str) -> None:
    assert_api_error(
        res,
        resource=RESOURCE,
        action=action,
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )


def assert_signup_error(res: Response, code: str, status_code: int) -> None:
    assert_api_error(
        res, resource=RESOURCE, action="signup", code=code, status_code=status_code
    )
