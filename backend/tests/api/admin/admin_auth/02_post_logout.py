from __future__ import annotations

from importlib import import_module

from tests.api._helpers import assert_api_success, get_base_url, log, print_body
from tests.api.admin.admin_auth.admin_auth_contract import assert_admin_auth_logout_data
from tests.api.admin.admin_auth.admin_auth_state import (
    build_session_from_state,
    read_admin_auth_state,
    write_admin_auth_state,
)


# From backend, run:
# python3 -m tests.api.admin.admin_auth.02_post_logout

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

    log("ADMIN AUTH POST LOGOUT")
    res = session.post(f"{BASE}/api/admin/v1/auth/logout", timeout=TIMEOUT)
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="logout")
    assert_admin_auth_logout_data(body)

    updated_state = dict(state)
    updated_state["logged_out"] = True
    write_admin_auth_state(updated_state)

    print("AGENT CHECK: logout response uses ok/data/meta/error")
    print("AGENT CHECK: logout response uses data.logged_out true")
    log("ADMIN AUTH POST LOGOUT PASSED")


if __name__ == "__main__":
    main()
