from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.support.api import assert_api_error, assert_api_success
from tests.support.helpers.export import RESOURCE, set_publish_target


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
    set_publish_target(db, owner="studio", repo="studio-site")

    res = admin_client.get("/api/admin/v1/export/status")

    connection = assert_api_success(res, resource=RESOURCE, action="status")["data"]["repo_connection"]
    assert (connection["owner"], connection["repo"], connection["remote_url"]) == (
        "studio",
        "studio-site",
        "git@github.com:studio/studio-site.git",
    )
