from __future__ import annotations

from importlib import import_module

import requests

from tests.api._helpers import assert_api_success, get_base_url, log, print_body
from tests.api.admin.admin_auth.admin_auth_contract import assert_admin_signup_user_data
from tests.api.admin.admin_auth.admin_signup_state import (
    build_session_from_signup_state,
    read_admin_signup_state,
)

BASE = get_base_url()
TIMEOUT = 10
RESOURCE = "admin.auth"
SIGNUP_STEP = "tests.api.admin.admin_auth.05_post_signup"


def _ensure_signup_state() -> dict:
    state = read_admin_signup_state()
    if state:
        return state

    import_module(SIGNUP_STEP).main()
    state = read_admin_signup_state()
    assert state, "admin signup step did not produce state"
    return state


def main() -> None:
    state = _ensure_signup_state()
    session = build_session_from_signup_state(state)

    log("ADMIN AUTH GET ME AFTER SIGNUP")
    res = session.get(f"{BASE}/api/admin/v1/auth/me", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="get")
    me_user = assert_admin_signup_user_data(body)

    signup_user = state.get("signup_user")
    assert isinstance(signup_user, dict), "admin signup state missing signup_user"
    assert me_user["id"] == signup_user["id"]
    assert me_user["username"] == signup_user["username"]
    assert me_user["email"] == signup_user["email"]

    log("ADMIN AUTH EMAIL LOGIN AFTER SIGNUP")
    login_session = requests.Session()
    res = login_session.post(
        f"{BASE}/api/admin/v1/auth/login",
        json={"email": state["signup_email"], "password": state["signup_password"]},
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="login")
    login_user = assert_admin_signup_user_data(body)
    assert login_user["id"] == signup_user["id"]
    assert login_user["email"] == signup_user["email"]
    assert res.headers.get("set-cookie") or res.headers.get("Set-Cookie")
    assert login_session.cookies.get_dict(), "email login should set a session cookie"

    print("AGENT CHECK: me after signup returns signup user email")
    print("AGENT CHECK: email login after signup succeeds and sets a cookie")
    log("ADMIN AUTH GET ME AFTER SIGNUP PASSED")


if __name__ == "__main__":
    main()
