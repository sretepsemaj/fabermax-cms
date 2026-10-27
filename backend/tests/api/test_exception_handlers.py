from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app
from tests.support.api import assert_api_error

SECRET = "hunter2-do-not-echo"


def test_validation_error_lists_invalid_fields(admin_client: TestClient) -> None:
    res = admin_client.put("/api/admin/v1/footer", json={"layout_preset": "not-a-layout"})

    body = assert_api_error(
        res, resource="admin.footer", action="update", code="VALIDATION_ERROR", status_code=422
    )
    details = body["error"]["details"]
    assert {"loc": ["body", "layout_preset"], "type": "literal_error"}.items() <= details[0].items()
    assert "layout_preset" in body["error"]["message"]


def test_validation_error_never_echoes_submitted_values(client: TestClient) -> None:
    res = client.post("/api/admin/v1/auth/login", json={"username": "admin", "password": {"value": SECRET}})

    assert_api_error(
        res, resource="admin.auth", action="login", code="VALIDATION_ERROR", status_code=422
    )
    assert SECRET not in res.text
    assert all("input" not in detail for detail in res.json()["error"]["details"])


def test_unknown_route_returns_envelope(client: TestClient) -> None:
    res = client.get("/api/admin/v1/no-such-thing")

    assert_api_error(res, resource="api", action="get", code="NOT_FOUND", status_code=404)


def test_wrong_method_returns_envelope(client: TestClient) -> None:
    res = client.delete("/api/public/v1/footer")

    assert_api_error(
        res, resource="public.footer", action="delete", code="METHOD_NOT_ALLOWED", status_code=405
    )


def test_unexpected_error_returns_generic_500(
    fresh_db: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    def broken(*_: object) -> None:
        raise RuntimeError(f"database at /opt/fabermax/secret-path failed: {SECRET}")

    monkeypatch.setattr("app.api.endpoints.public.footer.get_footer", broken)
    client = TestClient(app, raise_server_exceptions=False)

    res = client.get("/api/public/v1/footer")

    assert_api_error(
        res, resource="public.footer", action="get", code="INTERNAL_ERROR", status_code=500
    )
    assert SECRET not in res.text
    assert "/opt/fabermax" not in res.text
