from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from tests.support.api import assert_api_error, assert_api_success
from tests.support.helpers.export import RESOURCE, URL

REPOSITORY_URL = f"{URL}/repository"
CHECK_URL = f"{URL}/repository/check"
REACHABLE = "app.services.export.repository.remote_is_reachable"


@pytest.fixture
def key_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Deploy keys go to a temporary folder, never the server's real one."""
    monkeypatch.setenv("FABERMAX_DEPLOY_KEY_ROOT", str(tmp_path))
    return tmp_path


def _connect(client: TestClient, repository: str) -> dict:
    res = client.put(REPOSITORY_URL, json={"repository": repository})
    return assert_api_success(res, resource=RESOURCE, action="update")["data"]["connection"]


def test_put_repository_requires_admin(client: TestClient) -> None:
    res = client.put(REPOSITORY_URL, json={"repository": "studio/studio-site"})

    assert_api_error(res, resource="admin.auth", action="get", code="ADMIN_AUTH_UNAUTHORIZED", status_code=401)


@pytest.mark.parametrize(
    "repository",
    [
        "studio/studio-site",
        "https://github.com/studio/studio-site",
        "https://github.com/studio/studio-site/",
        "https://github.com/studio/studio-site.git",
        "github.com/studio/studio-site",
        "git@github.com:studio/studio-site.git",
        "  https://www.github.com/studio/studio-site  ",
    ],
)
def test_put_repository_accepts_common_github_addresses(admin_client: TestClient, repository: str) -> None:
    connection = _connect(admin_client, repository)

    assert (connection["owner"], connection["repo"], connection["remote_url"]) == (
        "studio",
        "studio-site",
        "git@github.com:studio/studio-site.git",
    )


@pytest.mark.parametrize(
    "repository",
    ["https://gitlab.com/studio/studio-site", "studio", "studio/site/extra", "studio/..", "-studio/site", "stu dio/site"],
)
def test_put_repository_rejects_what_is_not_a_github_repository(admin_client: TestClient, repository: str) -> None:
    res = admin_client.put(REPOSITORY_URL, json={"repository": repository})

    assert_api_error(res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422)


def test_put_repository_rejects_unknown_fields(admin_client: TestClient) -> None:
    res = admin_client.put(REPOSITORY_URL, json={"repository": "studio/studio-site", "branch": "gh-pages"})

    assert_api_error(res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422)


def test_put_repository_replaces_the_previous_one(admin_client: TestClient) -> None:
    _connect(admin_client, "studio/old-site")
    _connect(admin_client, "studio/new-site")

    res = admin_client.get(f"{URL}/status")

    connection = assert_api_success(res, resource=RESOURCE, action="status")["data"]["repo_connection"]
    assert connection["repo"] == "new-site"


def test_check_without_repository_returns_409(admin_client: TestClient) -> None:
    res = admin_client.post(CHECK_URL)

    assert_api_error(res, resource=RESOURCE, action="status", code="ADMIN_EXPORT_TARGET_MISSING", status_code=409)


def test_check_without_deploy_key_asks_for_one(admin_client: TestClient, key_root: Path) -> None:
    _connect(admin_client, "studio/studio-site")

    res = admin_client.post(CHECK_URL)

    result = assert_api_success(res, resource=RESOURCE, action="status")["data"]["result"]
    assert result["reachable"] is False
    assert "deploy key" in result["message"]


@pytest.mark.parametrize("reachable", [True, False])
def test_check_reports_whether_github_lets_the_key_in(
    admin_client: TestClient, key_root: Path, monkeypatch: pytest.MonkeyPatch, reachable: bool
) -> None:
    _connect(admin_client, "studio/studio-site")
    assert_api_success(admin_client.post(f"{URL}/deploy-key"), resource=RESOURCE, action="create")
    monkeypatch.setattr(REACHABLE, lambda **_: reachable)

    res = admin_client.post(CHECK_URL)

    result = assert_api_success(res, resource=RESOURCE, action="status")["data"]["result"]
    assert result["reachable"] is reachable
    assert "studio/studio-site" in result["message"]


def test_the_deploy_key_stays_in_the_given_key_folder(admin_client: TestClient, key_root: Path) -> None:
    _connect(admin_client, "studio/studio-site")

    res = admin_client.post(f"{URL}/deploy-key")

    key = assert_api_success(res, resource=RESOURCE, action="create")["data"]["connection"]["deploy_key"]
    assert key["configured"] is True
    assert Path(key["private_key_path"]).is_relative_to(key_root)
