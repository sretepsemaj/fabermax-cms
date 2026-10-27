from __future__ import annotations

import requests

from tests.api._helpers import assert_api_error, get_base_url, log, print_body
from tests.api.admin.admin_auth.admin_signup_state import get_signup_password

BASE = get_base_url()
TIMEOUT = 10
RESOURCE = "admin.auth"


def main() -> None:
    log("ADMIN AUTH POST SIGNUP EMAIL MISMATCH")
    res = requests.post(
        f"{BASE}/api/admin/v1/auth/signup",
        json={
            "email": "not-mismatch@example.com",
            "password": get_signup_password(),
            "invite_token": "test-mismatch-token",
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

    print("AGENT CHECK: signup email mismatch returns ADMIN_SIGNUP_INVITE_INVALID")
    log("ADMIN AUTH POST SIGNUP EMAIL MISMATCH PASSED")


if __name__ == "__main__":
    main()
