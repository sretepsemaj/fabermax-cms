from __future__ import annotations

from importlib import import_module

from tests.api._helpers import assert_api_error, get_base_url, log, print_body
from tests.api.admin.admin_auth.admin_auth_state import (
    STATE_PATH,
    build_session_from_state,
    clear_admin_auth_state,
    read_admin_auth_state,
)


# From backend, run:
# python3 -m tests.api.admin.admin_auth.03_get_me_after_logout

BASE = get_base_url()
TIMEOUT = 10
RESOURCE = "admin.auth"
LOGIN_STEP = "tests.api.admin.admin_auth.00_post_login"
LOGOUT_STEP = "tests.api.admin.admin_auth.02_post_logout"


def _ensure_logged_out_state() -> dict:
    state = read_admin_auth_state()
    if state.get("logged_out") is True:
        return state

    if not state:
        import_module(LOGIN_STEP).main()

    import_module(LOGOUT_STEP).main()
    state = read_admin_auth_state()
    assert state.get("logged_out") is True, "admin auth logout step did not mark state as logged out"
    return state


def main() -> None:
    state = _ensure_logged_out_state()
    session = build_session_from_state(state)

    try:
        log("ADMIN AUTH GET ME AFTER LOGOUT")
        res = session.get(f"{BASE}/api/admin/v1/auth/me", timeout=TIMEOUT)
        print_body(res)

        assert_api_error(
            res,
            resource=RESOURCE,
            action="get",
            code="ADMIN_AUTH_UNAUTHORIZED",
            status_code=401,
        )

        print("AGENT CHECK: me after logout returns ADMIN_AUTH_UNAUTHORIZED")
        log("ADMIN AUTH GET ME AFTER LOGOUT PASSED")
    finally:
        clear_admin_auth_state()
        print(f"AGENT CHECK: cleared admin auth state file {STATE_PATH}")


if __name__ == "__main__":
    main()
