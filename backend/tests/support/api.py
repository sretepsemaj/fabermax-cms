from __future__ import annotations

from typing import Any

from httpx import Response

ENVELOPE_KEYS = {"ok", "data", "meta", "error"}
META_REQUIRED_KEYS = {"resource", "action", "count"}
ERROR_REQUIRED_KEYS = {"code", "message"}


def assert_status(res: Response, expected_status: int) -> dict[str, Any]:
    assert res.status_code == expected_status, f"{res.status_code} -> {res.text}"

    try:
        body = res.json()
    except ValueError as exc:
        raise AssertionError(f"Response was not valid JSON: {res.text}") from exc

    assert isinstance(body, dict), f"Expected JSON object, got {type(body).__name__}"
    return body


def assert_api_envelope(body: dict[str, Any]) -> None:
    assert set(body.keys()) == ENVELOPE_KEYS, (
        f"Envelope keys mismatch. Expected {ENVELOPE_KEYS}, got {set(body.keys())}"
    )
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
    res: Response,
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
    res: Response,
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
    assert isinstance(error["message"], str) and error["message"], (
        "error.message must be a non-empty string"
    )

    return body
