from __future__ import annotations

from importlib import import_module

from tests.api._helpers import assert_api_success, get_base_url, log, print_body
from tests.api.admin.admin_auth.admin_auth_contract import assert_admin_auth_user_data
from tests.api.admin.admin_auth.admin_auth_state import (
    build_session_from_state,
    read_admin_auth_state,
)

# From backend, run:
# python3 -m tests.api.admin.admin_auth.01_get_me

BASE = get_base_url()
TIMEOUT = 10
RESOURCE = "admin.auth"
LOGIN_STEP = "tests.api.admin.admin_auth.00_post_login"


def _ensure_login_state() -> dict:
    state = read_admin_auth_state()
    if state:
        return state

    import_module(LOGIN_STEP).main()
    state = read_admin_auth_state()
    assert state, "admin auth login step did not produce state"
    return state


def main() -> None:
    state = _ensure_login_state()
    session = build_session_from_state(state)

    log("ADMIN AUTH GET ME")
    res = session.get(f"{BASE}/api/admin/v1/auth/me", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="get")
    me_user = assert_admin_auth_user_data(body)

    login_user = state.get("login_user")
    assert isinstance(login_user, dict), "admin auth state missing login_user"
    assert me_user["id"] == login_user["id"]
    assert me_user["username"] == login_user["username"]
    assert me_user["is_active"] == login_user["is_active"]

    print("AGENT CHECK: me response uses ok/data/meta/error")
    print("AGENT CHECK: me response uses data.user for the current session")
    log("ADMIN AUTH GET ME PASSED")


if __name__ == "__main__":
    main()
