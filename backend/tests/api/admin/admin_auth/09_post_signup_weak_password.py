from __future__ import annotations

import requests

from tests.api._helpers import assert_api_error, get_base_url, log, print_body

BASE = get_base_url()
TIMEOUT = 10
RESOURCE = "admin.auth"


def main() -> None:
    log("ADMIN AUTH POST SIGNUP WEAK PASSWORD")
    res = requests.post(
        f"{BASE}/api/admin/v1/auth/signup",
        json={
            "email": "weak@example.com",
            "password": "weak",
            "invite_token": "test-weak-token",
        },
        timeout=TIMEOUT,
    )
    print_body(res)

    assert_api_error(
        res,
        resource=RESOURCE,
        action="signup",
        code="ADMIN_SIGNUP_WEAK_PASSWORD",
        status_code=422,
    )

    print("AGENT CHECK: weak signup password returns ADMIN_SIGNUP_WEAK_PASSWORD")
    log("ADMIN AUTH POST SIGNUP WEAK PASSWORD PASSED")


if __name__ == "__main__":
    main()
