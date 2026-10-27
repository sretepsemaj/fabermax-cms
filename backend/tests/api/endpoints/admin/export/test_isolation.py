from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.services.export.manifest import create_export_run
from app.services.sites.context import use_site
from tests.support.api import assert_api_error, assert_api_success
from tests.support.helpers.export import RESOURCE, set_publish_target
from tests.support.helpers.sites import TwoSiteOwners
from tests.support.payloads.cms_pages import page_payload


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
        set_publish_target(db, owner="fabermax", repo="fabermax-site")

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


def test_setting_a_repository_changes_only_the_own_site(sites: TwoSiteOwners) -> None:
    res = sites.customer.client.put("/api/admin/v1/export/repository", json={"repository": "customer/customer-site"})
    assert_api_success(res, resource=RESOURCE, action="update")

    landing = sites.landing.client.get("/api/admin/v1/export/status")
    customer = sites.customer.client.get("/api/admin/v1/export/status")

    assert assert_api_success(landing, resource=RESOURCE, action="status")["data"]["repo_connection"]["repo"] == ""
    assert assert_api_success(customer, resource=RESOURCE, action="status")["data"]["repo_connection"]["repo"] == "customer-site"
