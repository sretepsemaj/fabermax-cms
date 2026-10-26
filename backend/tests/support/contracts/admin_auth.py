from __future__ import annotations

from typing import Any

# Every user has the same keys; email is null for users created without one.
ADMIN_USER_KEYS = {"id", "username", "email", "is_active", "last_login_at"}
LOGOUT_KEYS = {"logged_out"}


def assert_admin_user_data(data: Any, *, with_email: bool) -> dict[str, Any]:
    """`data` of the login, signup and me responses: `{"user": {...}}`."""
    assert isinstance(data, dict), "auth response data must be an object"
    assert set(data.keys()) == {"user"}, f"auth data keys mismatch: {set(data)}"

    user = data["user"]
    assert_admin_user_contract(user, with_email=with_email)
    return user


def assert_admin_user_contract(user: Any, *, with_email: bool) -> None:
    assert isinstance(user, dict), "user must be an object"
    assert set(user.keys()) == ADMIN_USER_KEYS, (
        f"user keys mismatch: missing {ADMIN_USER_KEYS - set(user)}, "
        f"extra {set(user) - ADMIN_USER_KEYS}"
    )

    assert isinstance(user["id"], int)
    assert isinstance(user["username"], str) and user["username"]
    assert isinstance(user["is_active"], bool)
    last_login_at = user["last_login_at"]
    assert last_login_at is None or (
        isinstance(last_login_at, str) and last_login_at.endswith(("Z", "+00:00"))
    ), f"last_login_at must be null or carry a UTC offset: {last_login_at!r}"
    if with_email:
        assert isinstance(user["email"], str) and user["email"]
    else:
        assert user["email"] is None


def assert_logout_data(data: Any) -> None:
    assert isinstance(data, dict), "logout data must be an object"
    assert set(data.keys()) == LOGOUT_KEYS, f"logout keys mismatch: {set(data)}"
    assert data["logged_out"] is True
