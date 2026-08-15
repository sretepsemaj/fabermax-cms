from __future__ import annotations

from typing import Any


EXPECTED_ADMIN_USER_KEYS = {"id", "username", "is_active", "last_login_at"}
EXPECTED_ADMIN_SIGNUP_USER_KEYS = {"id", "username", "email", "is_active", "last_login_at"}


def assert_admin_user_contract(user: dict[str, Any]) -> None:
    assert set(user.keys()) == EXPECTED_ADMIN_USER_KEYS
    assert isinstance(user["id"], int)
    assert isinstance(user["username"], str)
    assert isinstance(user["is_active"], bool)
    assert user["last_login_at"] is None or isinstance(user["last_login_at"], str)


def assert_admin_auth_user_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "auth response data must be an object"
    assert "user" in data, "auth response data must contain user"

    user = data["user"]
    assert isinstance(user, dict), "data.user must be an object"
    assert_admin_user_contract(user)
    return user


def assert_admin_auth_logout_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "logout response data must be an object"
    assert set(data.keys()) == {"logged_out"}
    assert data["logged_out"] is True
    return data


def assert_admin_signup_user_contract(user: dict[str, Any]) -> None:
    assert set(user.keys()) == EXPECTED_ADMIN_SIGNUP_USER_KEYS
    assert isinstance(user["id"], int)
    assert isinstance(user["username"], str)
    assert isinstance(user["email"], str)
    assert isinstance(user["is_active"], bool)
    assert user["last_login_at"] is None or isinstance(user["last_login_at"], str)


def assert_admin_signup_user_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "signup response data must be an object"
    assert "user" in data, "signup response data must contain user"

    user = data["user"]
    assert isinstance(user, dict), "data.user must be an object"
    assert_admin_signup_user_contract(user)
    return user
