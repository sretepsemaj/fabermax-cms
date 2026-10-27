from __future__ import annotations

import requests

from tests.api._helpers import assert_api_error, get_base_url, log, print_body
from tests.api.admin.admin_auth.admin_signup_state import get_signup_password

BASE = get_base_url()
TIMEOUT = 10
RESOURCE = "admin.auth"


def main() -> None:
    log("ADMIN AUTH POST SIGNUP DUPLICATE ACCOUNT")
    res = requests.post(
        f"{BASE}/api/admin/v1/auth/signup",
        json={
            "email": "duplicate@example.com",
            "password": get_signup_password(),
            "invite_token": "test-duplicate-token",
        },
        timeout=TIMEOUT,
    )
    print_body(res)

    assert_api_error(
        res,
        resource=RESOURCE,
        action="signup",
        code="ADMIN_SIGNUP_ACCOUNT_EXISTS",
        status_code=409,
    )

    print("AGENT CHECK: duplicate signup returns ADMIN_SIGNUP_ACCOUNT_EXISTS")
    log("ADMIN AUTH POST SIGNUP DUPLICATE ACCOUNT PASSED")


if __name__ == "__main__":
    main()
