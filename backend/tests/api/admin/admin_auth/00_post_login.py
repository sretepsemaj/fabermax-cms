from __future__ import annotations

import requests

from tests.api._helpers import (
    assert_api_success,
    get_admin_credentials,
    get_base_url,
    log,
    print_body,
)
from tests.api.admin.admin_auth.admin_auth_contract import assert_admin_auth_user_data
from tests.api.admin.admin_auth.admin_auth_state import (
    STATE_PATH,
    write_admin_auth_state,
)

# From backend, run:
# python3 -m tests.api.admin.admin_auth.00_post_login

BASE = get_base_url()
TIMEOUT = 10
RESOURCE = "admin.auth"


def main() -> None:
    session = requests.Session()
    username, password = get_admin_credentials()

    log("ADMIN AUTH POST LOGIN")
    res = session.post(
        f"{BASE}/api/admin/v1/auth/login",
        json={"username": username, "password": password},
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="login")
    user = assert_admin_auth_user_data(body)
    assert user["username"] == username

    response_set_cookie = res.headers.get("set-cookie") or res.headers.get("Set-Cookie")
    assert response_set_cookie, "login response should include Set-Cookie header"

    cookies = session.cookies.get_dict()
    assert cookies, "login should set a session cookie"
    cookie_name, cookie_value = next(iter(cookies.items()))
    assert cookie_name, "session cookie name must not be empty"
    assert cookie_value, "session cookie value must not be empty"

    write_admin_auth_state(
        {
            "login_user": user,
            "session_cookie": {"name": cookie_name, "value": cookie_value},
        }
    )

    print("AGENT CHECK: login response uses ok/data/meta/error")
    print("AGENT CHECK: login response uses data.user")
    print("AGENT CHECK: login sets a session cookie")
    print(f"AGENT CHECK: wrote admin auth state to {STATE_PATH}")
    log("ADMIN AUTH POST LOGIN PASSED")


if __name__ == "__main__":
    main()
