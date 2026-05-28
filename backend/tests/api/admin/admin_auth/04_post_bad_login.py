from __future__ import annotations

import requests

from tests.api._helpers import (
    assert_api_error,
    get_admin_credentials,
    get_base_url,
    log,
    print_body,
)


# From backend, run:
# python3 -m tests.api.admin.admin_auth.04_post_bad_login

BASE = get_base_url()
TIMEOUT = 10
RESOURCE = "admin.auth"


def main() -> None:
    bad_session = requests.Session()
    username, _password = get_admin_credentials()

    log("ADMIN AUTH POST BAD LOGIN")
    res = bad_session.post(
        f"{BASE}/api/admin/v1/auth/login",
        json={"username": username, "password": "wrong-password"},
        timeout=TIMEOUT,
    )
    print_body(res)

    assert_api_error(
        res,
        resource=RESOURCE,
        action="login",
        code="ADMIN_AUTH_UNAUTHORIZED",
        status_code=401,
    )

    print("AGENT CHECK: bad login returns ADMIN_AUTH_UNAUTHORIZED")
    log("ADMIN AUTH POST BAD LOGIN PASSED")


if __name__ == "__main__":
    main()
