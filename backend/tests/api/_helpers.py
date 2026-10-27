from __future__ import annotations

import json
import os
from typing import Any

import requests

ENVELOPE_KEYS = {"ok", "data", "meta", "error"}
META_REQUIRED_KEYS = {"resource", "action", "count"}
ERROR_REQUIRED_KEYS = {"code", "message"}


def log(title: str) -> None:
    print(f"\n--- {title} ---")


def print_body(res: requests.Response) -> None:
    try:
        print(json.dumps(res.json(), indent=2, sort_keys=True))
    except requests.exceptions.JSONDecodeError:
        print(res.text)


def get_base_url() -> str:
    return os.getenv("BASE", "http://localhost:4010")


def get_admin_credentials() -> tuple[str, str]:
    username = os.getenv("ADMIN_USERNAME", "admin")
    password = os.getenv("ADMIN_PASSWORD", "test-password")
    return username, password


def login_admin(*, base: str | None = None, timeout: int = 10) -> requests.Session:
    session = requests.Session()
    username, password = get_admin_credentials()
    api_base = base or get_base_url()

    log("ADMIN LOGIN")
    res = session.post(
        f"{api_base}/api/admin/v1/auth/login",
        json={"username": username, "password": password},
        timeout=timeout,
    )
    print_body(res)
    assert res.status_code == 200, f"Login failed: {res.status_code} -> {res.text}"

    return session


def assert_status(res: requests.Response, expected_status: int) -> dict[str, Any]:
    assert res.status_code == expected_status, f"{res.status_code} -> {res.text}"

    try:
        body = res.json()
    except Exception as exc:
        raise AssertionError(f"Response was not valid JSON: {res.text}") from exc

    assert isinstance(body, dict), f"Expected JSON object, got {type(body).__name__}"
    return body


def assert_api_envelope(body: dict[str, Any]) -> None:
    assert set(body.keys()) == ENVELOPE_KEYS, (
        f"Envelope keys mismatch. Expected {ENVELOPE_KEYS}, got {set(body.keys())}"
    )

    assert "detail" not in body, "Response should not use FastAPI's default detail wrapper"
    assert isinstance(body["ok"], bool), "ok must be a boolean"

    meta = body["meta"]
    assert isinstance(meta, dict), "meta must be an object"
    assert META_REQUIRED_KEYS <= set(meta.keys()), (
        f"meta missing keys: {META_REQUIRED_KEYS - set(meta.keys())}"
    )

    assert isinstance(meta["resource"], str), "meta.resource must be a string"
    assert isinstance(meta["action"], str), "meta.action must be a string"

    if meta["count"] is not None:
        assert isinstance(meta["count"], int), "meta.count must be an int or null"


def assert_api_success(
    res: requests.Response,
    *,
    resource: str,
    action: str,
    status_code: int = 200,
) -> dict[str, Any]:
    body = assert_status(res, status_code)
    assert_api_envelope(body)

    assert body["ok"] is True
    assert body["data"] is not None
    assert body["error"] is None
    assert body["meta"]["resource"] == resource
    assert body["meta"]["action"] == action

    return body


def assert_api_error(
    res: requests.Response,
    *,
    resource: str,
    action: str,
    code: str,
    status_code: int,
) -> dict[str, Any]:
    body = assert_status(res, status_code)
    assert_api_envelope(body)

    assert body["ok"] is False
    assert body["data"] is None
    assert body["meta"]["resource"] == resource
    assert body["meta"]["action"] == action

    error = body["error"]
    assert isinstance(error, dict), "error must be an object"
    assert ERROR_REQUIRED_KEYS <= set(error.keys()), (
        f"error missing keys: {ERROR_REQUIRED_KEYS - set(error.keys())}"
    )
    assert error["code"] == code
    assert isinstance(error["message"], str)
    assert error["message"], "error.message must not be empty"

    return body


def assert_api_list_data(body: dict[str, Any]) -> list[dict[str, Any]]:
    data = body["data"]
    assert isinstance(data, dict), "data must be an object for list responses"
    assert "items" in data, "list data must contain items"

    items = data["items"]
    assert isinstance(items, list), "data.items must be a list"

    assert body["meta"]["count"] == len(items), (
        f"meta.count should equal len(data.items): {body['meta']['count']} != {len(items)}"
    )

    return items


def assert_api_page_data(body: dict[str, Any]) -> dict[str, Any]:
    data = body["data"]
    assert isinstance(data, dict), "data must be an object for page responses"
    assert "page" in data, "page response data must contain page"

    page = data["page"]
    assert isinstance(page, dict), "data.page must be an object"

    return page
