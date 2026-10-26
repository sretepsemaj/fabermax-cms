from __future__ import annotations

from typing import Any

ADMIN_USER_KEYS = {"id", "username", "is_active", "last_login_at"}
# Users created through signup also carry an email; legacy users omit the key.
ADMIN_USER_WITH_EMAIL_KEYS = ADMIN_USER_KEYS | {"email"}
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
    expected = ADMIN_USER_WITH_EMAIL_KEYS if with_email else ADMIN_USER_KEYS
    assert set(user.keys()) == expected, (
        f"user keys mismatch: missing {expected - set(user)}, "
        f"extra {set(user) - expected}"
    )

    assert isinstance(user["id"], int)
    assert isinstance(user["username"], str) and user["username"]
    assert isinstance(user["is_active"], bool)
    assert user["last_login_at"] is None or isinstance(user["last_login_at"], str)
    if with_email:
        assert isinstance(user["email"], str) and user["email"]


def assert_logout_data(data: Any) -> None:
    assert isinstance(data, dict), "logout data must be an object"
    assert set(data.keys()) == LOGOUT_KEYS, f"logout keys mismatch: {set(data)}"
    assert data["logged_out"] is True
