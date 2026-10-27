from __future__ import annotations

import requests

from tests.api._helpers import assert_api_success, get_base_url, log, print_body
from tests.api.admin.admin_auth.admin_auth_contract import assert_admin_signup_user_data
from tests.api.admin.admin_auth.admin_signup_state import (
    STATE_PATH,
    get_signup_email,
    get_signup_invite_token,
    get_signup_password,
    write_admin_signup_state,
)

BASE = get_base_url()
TIMEOUT = 10
RESOURCE = "admin.auth"


def main() -> None:
    session = requests.Session()
    email = get_signup_email()
    password = get_signup_password()
    invite_token = get_signup_invite_token()

    log("ADMIN AUTH POST SIGNUP")
    res = session.post(
        f"{BASE}/api/admin/v1/auth/signup",
        json={"email": email, "password": password, "invite_token": invite_token},
        timeout=TIMEOUT,
    )
    print_body(res)

    body = assert_api_success(res, resource=RESOURCE, action="signup")
    user = assert_admin_signup_user_data(body)
    assert user["email"] == email
    assert user["username"] == email

    response_set_cookie = res.headers.get("set-cookie") or res.headers.get("Set-Cookie")
    assert response_set_cookie, "signup response should include Set-Cookie header"

    cookies = session.cookies.get_dict()
    assert cookies, "signup should set a session cookie"
    cookie_name, cookie_value = next(iter(cookies.items()))
    assert cookie_name, "session cookie name must not be empty"
    assert cookie_value, "session cookie value must not be empty"

    write_admin_signup_state(
        {
            "signup_user": user,
            "signup_email": email,
            "signup_password": password,
            "signup_invite_token": invite_token,
            "session_cookie": {"name": cookie_name, "value": cookie_value},
        }
    )

    print("AGENT CHECK: signup response uses ok/data/meta/error")
    print("AGENT CHECK: signup response uses data.user with email")
    print("AGENT CHECK: signup sets a session cookie")
    print(f"AGENT CHECK: wrote admin signup state to {STATE_PATH}")
    log("ADMIN AUTH POST SIGNUP PASSED")


if __name__ == "__main__":
    main()
