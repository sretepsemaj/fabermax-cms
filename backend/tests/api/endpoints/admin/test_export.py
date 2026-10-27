from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import SitePublishTarget
from app.schemas.export import ExportPublishResult
from app.services.export.manifest import create_export_run
from app.services.export.publisher import ExportPublishError
from app.services.sites.context import active_site_id, use_site
from tests.support.api import assert_api_error, assert_api_success
from tests.support.helpers.sites import TwoSiteOwners
from tests.support.payloads.cms_pages import page_payload

PUBLISH_URL = "/api/admin/v1/export/publish"
RESOURCE = "admin.export"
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


def _set_publish_target(db: Session, *, owner: str, repo: str) -> None:
    db.add(
        SitePublishTarget(
            site_id=active_site_id(db),
            owner=owner,
            repo=repo,
            remote_url=f"git@github.com:{owner}/{repo}.git",
        )
    )
    db.commit()


def test_status_without_publish_target_is_not_configured(admin_client: TestClient) -> None:
    res = admin_client.get("/api/admin/v1/export/status")

    connection = assert_api_success(res, resource=RESOURCE, action="status")["data"]["repo_connection"]
    assert (connection["repo"], connection["remote_url"], connection["ready_for_push"]) == ("", "", False)


def test_deploy_key_without_publish_target_returns_409(admin_client: TestClient) -> None:
    res = admin_client.post("/api/admin/v1/export/deploy-key")

    assert_api_error(
        res, resource=RESOURCE, action="create", code="ADMIN_EXPORT_TARGET_MISSING", status_code=409
    )


def test_status_reports_the_sites_own_publish_target(admin_client: TestClient, db: Session) -> None:
    _set_publish_target(db, owner="studio", repo="studio-site")

    res = admin_client.get("/api/admin/v1/export/status")

    connection = assert_api_success(res, resource=RESOURCE, action="status")["data"]["repo_connection"]
    assert (connection["owner"], connection["repo"], connection["remote_url"]) == (
        "studio",
        "studio-site",
        "git@github.com:studio/studio-site.git",
    )


def _run_ids(client: TestClient) -> set[str]:
    items = assert_api_success(client.get("/api/admin/v1/export/runs"), resource=RESOURCE, action="list")["data"]["items"]
    return {run["id"] for run in items}


def test_export_history_shows_only_the_sites_own_runs(sites: TwoSiteOwners, db: Session) -> None:
    with use_site(sites.landing.site.id):
        landing_run = create_export_run(db, status="preflight_failed", stage="preflight")
    with use_site(sites.customer.site.id):
        customer_run = create_export_run(db, status="preflight_failed", stage="preflight")

    assert _run_ids(sites.landing.client) == {landing_run.id}
    assert _run_ids(sites.customer.client) == {customer_run.id}


def test_another_sites_export_run_is_not_found(sites: TwoSiteOwners, db: Session) -> None:
    with use_site(sites.landing.site.id):
        run = create_export_run(db, status="preflight_failed", stage="preflight")

    res = sites.customer.client.get(f"/api/admin/v1/export/runs/{run.id}")

    assert_api_error(res, resource=RESOURCE, action="get", code="ADMIN_EXPORT_RUN_NOT_FOUND", status_code=404)


def test_publish_target_belongs_to_one_site(sites: TwoSiteOwners, db: Session) -> None:
    with use_site(sites.landing.site.id):
        _set_publish_target(db, owner="fabermax", repo="fabermax-site")

    landing = sites.landing.client.get("/api/admin/v1/export/status")
    customer = sites.customer.client.get("/api/admin/v1/export/status")

    assert assert_api_success(landing, resource=RESOURCE, action="status")["data"]["repo_connection"]["repo"] == "fabermax-site"
    assert assert_api_success(customer, resource=RESOURCE, action="status")["data"]["repo_connection"]["repo"] == ""
    deploy_key = sites.customer.client.post("/api/admin/v1/export/deploy-key")
    assert_api_error(deploy_key, resource=RESOURCE, action="create", code="ADMIN_EXPORT_TARGET_MISSING", status_code=409)


def test_preflight_checks_only_the_sites_own_pages(sites: TwoSiteOwners) -> None:
    sites.landing.client.post("/api/admin/v1/pages", json=page_payload("/pricing"))

    landing = sites.landing.client.post("/api/admin/v1/export/preflight")
    customer = sites.customer.client.post("/api/admin/v1/export/preflight")

    landing_summary = assert_api_success(landing, resource=RESOURCE, action="preflight")["data"]["summary"]
    customer_summary = assert_api_success(customer, resource=RESOURCE, action="preflight")["data"]["summary"]
    assert landing_summary["published_page_count"] == 1
    assert customer_summary["published_page_count"] == 0
