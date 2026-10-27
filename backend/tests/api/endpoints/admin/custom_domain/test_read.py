from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.services.sites.context import use_site
from tests.support.api import assert_api_error, assert_api_success
from tests.support.helpers.custom_domain import (
    PAGES_HOST,
    RESOURCE,
    URL,
    install_fake_dns,
)
from tests.support.helpers.export import set_publish_target
from tests.support.helpers.sites import TwoSiteOwners


def _read(client: TestClient) -> dict:
    return assert_api_success(client.get(URL), resource=RESOURCE, action="get")["data"]["custom_domain"]


def test_get_custom_domain_requires_admin(client: TestClient) -> None:
    res = client.get(URL)

    assert_api_error(res, resource="admin.auth", action="get", code="ADMIN_AUTH_UNAUTHORIZED", status_code=401)


def test_get_custom_domain_is_empty_without_a_github_repository(admin_client: TestClient) -> None:
    assert _read(admin_client) == {"domain": None, "github_pages_host": None, "mail_records": None}


def test_get_custom_domain_is_empty_until_one_is_saved(admin_client: TestClient, db: Session) -> None:
    set_publish_target(db, owner="studio", repo="studio-site")

    assert _read(admin_client) == {"domain": None, "github_pages_host": PAGES_HOST, "mail_records": None}


def test_custom_domain_belongs_to_one_site(sites: TwoSiteOwners, db: Session, monkeypatch: pytest.MonkeyPatch) -> None:
    install_fake_dns(monkeypatch)
    for owner in (sites.landing, sites.customer):
        with use_site(owner.site.id):
            set_publish_target(db, owner="studio", repo=f"site-{owner.site.id}")
    assert_api_success(sites.landing.client.put(URL, json={"domain": "example.com"}), resource=RESOURCE, action="update")

    assert _read(sites.landing.client)["domain"] == "example.com"
    assert _read(sites.customer.client)["domain"] is None
