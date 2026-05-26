from __future__ import annotations

from typing import Any

import os

import requests

from tests.api._helpers import assert_api_error, assert_api_success, log, print_body


# From backend, run:
# python3 -m tests.api.admin_auth.admin_auth_flow

BASE = os.getenv("BASE", "http://localhost:4000")
TIMEOUT = 10
RESOURCE = "admin.auth"


def assert_user_contract(user: dict[str, Any]) -> None:
    assert set(user.keys()) == {"id", "username", "is_active", "last_login_at"}
    assert isinstance(user["id"], int)
    assert isinstance(user["username"], str)
    assert isinstance(user["is_active"], bool)
    assert user["last_login_at"] is None or isinstance(user["last_login_at"], str)


def assert_user_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "auth response data must be an object"
    assert "user" in data, "auth response data must contain user"

    user = data["user"]
    assert isinstance(user, dict), "data.user must be an object"
    assert_user_contract(user)
    return user


def main() -> None:
    session = requests.Session()

    log("ADMIN LOGIN RETURNS AGENT ENVELOPE")
    res = session.post(
        f"{BASE}/api/admin/v1/auth/login",
        json={"username": "admin", "password": "password"},
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="login")
    login_user = assert_user_data(body)
    assert login_user["username"] == "admin"

    print("AGENT CHECK: login response uses data.user and sets a session cookie")
    assert session.cookies, "login should set a session cookie"

    log("ADMIN ME RETURNS CURRENT USER ENVELOPE")
    res = session.get(f"{BASE}/api/admin/v1/auth/me", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="get")
    me_user = assert_user_data(body)
    assert me_user["id"] == login_user["id"]
    assert me_user["username"] == login_user["username"]

    print("AGENT CHECK: me response uses data.user for the current session")

    log("ADMIN LOGOUT RETURNS AGENT ENVELOPE")
    res = session.post(f"{BASE}/api/admin/v1/auth/logout", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="logout")
    data = body["data"]
    assert isinstance(data, dict), "logout data must be an object"
    assert data["logged_out"] is True

    print("AGENT CHECK: logout response uses data.logged_out")

    log("ADMIN ME AFTER LOGOUT RETURNS UNAUTHORIZED ENVELOPE")
    res = session.get(f"{BASE}/api/admin/v1/auth/me", timeout=TIMEOUT)
    print_body(res)

    assert_api_error(
        res,
        resource=RESOURCE,
        action="get",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )

    print("AGENT CHECK: expired/missing session returns ADMIN_AUTH_UNAUTHORIZED")

    log("ADMIN BAD LOGIN RETURNS UNAUTHORIZED ENVELOPE")
    bad_session = requests.Session()
    res = bad_session.post(
        f"{BASE}/api/admin/v1/auth/login",
        json={"username": "admin", "password": "wrong-password"},
        timeout=TIMEOUT,
    )
    print_body(res)

    assert_api_error(
        res,
        resource=RESOURCE,
        action="login",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )

    print("AGENT CHECK: failed login returns ADMIN_AUTH_UNAUTHORIZED without detail wrapper")
    log("ADMIN AUTH AGENT CONTRACT FLOW PASSED")


if __name__ == "__main__":
    main()

