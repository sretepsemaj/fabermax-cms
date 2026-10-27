from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.schemas.export import ExportPublishResult
from app.services.export.publisher import ExportPublishError
from tests.support.api import assert_api_error, assert_api_success
from tests.support.helpers.export import RESOURCE, URL

PUBLISH_URL = f"{URL}/publish"
PUBLISH = "app.api.endpoints.admin.export.publish_latest_export"

# What raw git output can look like: a remote URL and a server key path.
RAW_GIT_FAILURE = (
    "fatal: Could not read from remote repository git@github.com:customer/site.git "
    "using key /opt/fabermax/secrets/ssh/site/id_ed25519"
)


def _raise(error: Exception):
    def publish(_db: object) -> ExportPublishResult:
        raise error

    return publish


def test_publish_requires_admin(client: TestClient) -> None:
    res = client.post(PUBLISH_URL)

    assert_api_error(
        res, resource="admin.auth", action="get", code="ADMIN_AUTH_UNAUTHORIZED", status_code=401
    )


@pytest.mark.parametrize("status", ["blocked", "unchanged", "published"])
def test_publish_returns_result_for_completed_attempt(
    admin_client: TestClient, monkeypatch: pytest.MonkeyPatch, status: str
) -> None:
    result = ExportPublishResult(status=status, message="Synthetic result")  # type: ignore[arg-type]
    monkeypatch.setattr(PUBLISH, lambda _db: result)

    res = admin_client.post(PUBLISH_URL)

    body = assert_api_success(res, resource=RESOURCE, action="publish")
    assert body["data"]["result"]["status"] == status


def test_publish_failure_returns_error_envelope(
    admin_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(PUBLISH, _raise(RuntimeError(RAW_GIT_FAILURE)))

    res = admin_client.post(PUBLISH_URL)

    assert_api_error(
        res,
        resource=RESOURCE,
        action="publish",
        code="ADMIN_EXPORT_PUBLISH_FAILED",
        status_code=500,
    )


def test_publish_failure_hides_raw_git_output(
    admin_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(PUBLISH, _raise(RuntimeError(RAW_GIT_FAILURE)))

    res = admin_client.post(PUBLISH_URL)

    assert "git@github.com" not in res.text
    assert "/opt/fabermax" not in res.text


def test_known_publish_failure_returns_safe_message(
    admin_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    error = ExportPublishError("GitHub publish failed during `git push`.", detail=RAW_GIT_FAILURE)
    monkeypatch.setattr(PUBLISH, _raise(error))

    res = admin_client.post(PUBLISH_URL)

    body = assert_api_error(
        res, resource=RESOURCE, action="publish", code="ADMIN_EXPORT_PUBLISH_FAILED", status_code=502
    )
    assert body["error"]["message"] == "GitHub publish failed during `git push`."
    assert "/opt/fabermax" not in res.text
