from __future__ import annotations

from importlib import import_module

import requests

from tests.api._helpers import assert_api_error, get_base_url, log, print_body
from tests.api.admin.admin_auth.admin_signup_state import (
    clear_admin_signup_state,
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

    try:
        log("ADMIN AUTH POST SIGNUP ACCEPTED INVITE REUSE")
        res = requests.post(
            f"{BASE}/api/admin/v1/auth/signup",
            json={
                "email": state["signup_email"],
                "password": state["signup_password"],
                "invite_token": state["signup_invite_token"],
            },
            timeout=TIMEOUT,
        )
        print_body(res)

        assert_api_error(
            res,
            resource=RESOURCE,
            action="signup",
            code="ADMIN_SIGNUP_INVITE_INVALID",
            status_code=401,
        )

        print("AGENT CHECK: accepted invite reuse returns ADMIN_SIGNUP_INVITE_INVALID")
        log("ADMIN AUTH POST SIGNUP ACCEPTED INVITE REUSE PASSED")
    finally:
        clear_admin_signup_state()


if __name__ == "__main__":
    main()
