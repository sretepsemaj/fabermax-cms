from __future__ import annotations

import os

import requests

from tests.api._helpers import (
    assert_api_error,
    assert_api_success,
    log,
    print_body,
)
from tests.api.admin.assets.assets_state import clear_assets_state, read_assets_state


# From backend, run:
# python3 -m tests.api.assets.admin.test_assets_d

BASE = os.getenv("BASE", "http://localhost:4000")
TIMEOUT = 10
RESOURCE = "admin.assets"


def login() -> requests.Session:
    session = requests.Session()

    log("ADMIN LOGIN")
    res = session.post(
        f"{BASE}/api/admin/v1/auth/login",
        json={"username": "admin", "password": "password"},
        timeout=TIMEOUT,
    )
    print_body(res)
    assert res.status_code == 200, f"Login failed: {res.status_code} -> {res.text}"

    return session


def main() -> None:
    state = read_assets_state()
    assert state is not None, (
        "No assets state found. Run this first:\n"
        "python3 -m tests.api.assets.admin.test_assets_cru"
    )

    file_key = state["asset"]["file_key"]
    session = login()

    try:
        log("ADMIN DELETE ASSET")
        res = session.delete(f"{BASE}/api/admin/v1/assets/{file_key}", timeout=TIMEOUT)
        print_body(res)

        body = assert_api_success(res, resource=RESOURCE, action="delete")
        data = body["data"]
        assert isinstance(data, dict), "delete data must be an object"
        assert data["deleted"] is True
        assert data["soft_deleted"] is True
        assert data["file_key"] == file_key
        assert isinstance(data["asset"], dict)
        assert data["asset"]["is_deleted"] is True

        print("AGENT CHECK: delete response uses data.deleted, data.soft_deleted, data.file_key")

        log("ADMIN GET DELETED ASSET RETURNS AGENT ERROR")
        res = session.get(f"{BASE}/api/admin/v1/assets/{file_key}", timeout=TIMEOUT)
        print_body(res)

        assert_api_error(
            res,
            resource=RESOURCE,
            action="get",
            code="ADMIN_ASSET_NOT_FOUND",
            status_code=404,
        )

        print("AGENT CHECK: deleted asset returns ADMIN_ASSET_NOT_FOUND without detail wrapper")
    finally:
        clear_assets_state()

    log("ADMIN ASSETS DELETE PASSED")


if __name__ == "__main__":
    main()

