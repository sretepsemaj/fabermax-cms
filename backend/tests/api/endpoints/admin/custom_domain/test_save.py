from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.services.sites.context import use_site
from tests.support.api import assert_api_error, assert_api_success
from tests.support.helpers.custom_domain import (
    MAIL,
    PAGES_HOST,
    RESOURCE,
    URL,
    FakeDns,
    install_fake_dns,
)
from tests.support.helpers.export import set_publish_target
from tests.support.helpers.sites import TwoSiteOwners


@pytest.fixture
def dns(monkeypatch: pytest.MonkeyPatch) -> FakeDns:
    return install_fake_dns(monkeypatch)


@pytest.fixture
def connected(admin_client: TestClient, db: Session, dns: FakeDns) -> TestClient:
    set_publish_target(db, owner="Studio", repo="studio-site")
    return admin_client


def _save(client: TestClient, domain: str) -> dict:
    res = client.put(URL, json={"domain": domain})
    return assert_api_success(res, resource=RESOURCE, action="update")["data"]["custom_domain"]


def test_put_custom_domain_requires_admin(client: TestClient) -> None:
    res = client.put(URL, json={"domain": "example.com"})

    assert_api_error(res, resource="admin.auth", action="get", code="ADMIN_AUTH_UNAUTHORIZED", status_code=401)


def test_put_custom_domain_needs_a_github_repository_first(admin_client: TestClient, dns: FakeDns) -> None:
    res = admin_client.put(URL, json={"domain": "example.com"})

    assert_api_error(res, resource=RESOURCE, action="update", code="ADMIN_EXPORT_TARGET_MISSING", status_code=409)


@pytest.mark.parametrize(
    ("domain", "saved"),
    [
        ("example.com", "example.com"),
        ("  WWW.Example.COM  ", "www.example.com"),
        ("https://example.com/", "example.com"),
        ("example.com.", "example.com"),
        ("blog.example.co.uk", "blog.example.co.uk"),
        ("café.com", "xn--caf-dma.com"),
    ],
)
def test_put_custom_domain_saves_the_bare_domain_name(connected: TestClient, domain: str, saved: str) -> None:
    assert _save(connected, domain)["domain"] == saved


@pytest.mark.parametrize(
    "domain",
    [
        "example",
        "example.com/about",
        "example.com:8080",
        "ftp://example.com",
        "exa mple.com",
        "-example.com",
        "example..com",
        "example.123",
        "studio.github.io",
        "github.io",
        "wendy.cms.fabermax.com",
        "localhost",
    ],
)
def test_put_custom_domain_rejects_what_is_not_an_own_domain(connected: TestClient, domain: str) -> None:
    res = connected.put(URL, json={"domain": domain})

    assert_api_error(res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422)


def test_put_custom_domain_rejects_unknown_fields(connected: TestClient) -> None:
    res = connected.put(URL, json={"domain": "example.com", "https": True})

    assert_api_error(res, resource=RESOURCE, action="update", code="VALIDATION_ERROR", status_code=422)


def test_put_custom_domain_names_the_github_pages_host_to_point_at(connected: TestClient) -> None:
    assert _save(connected, "example.com")["github_pages_host"] == PAGES_HOST


def test_put_custom_domain_records_the_mail_servers_before_any_dns_change(connected: TestClient, dns: FakeDns) -> None:
    dns.answers[("example.com", "MX")] = MAIL

    assert _save(connected, "example.com")["mail_records"] == MAIL


def test_put_custom_domain_leaves_mail_unread_when_dns_does_not_answer(connected: TestClient, dns: FakeDns) -> None:
    dns.answers[("example.com", "MX")] = None

    assert _save(connected, "example.com")["mail_records"] is None


def test_saving_the_same_domain_again_keeps_the_first_mail_reading(connected: TestClient, dns: FakeDns) -> None:
    dns.answers[("example.com", "MX")] = MAIL
    _save(connected, "example.com")
    dns.answers[("example.com", "MX")] = ["mx.elsewhere.example"]

    assert _save(connected, "example.com")["mail_records"] == MAIL


def test_a_new_domain_takes_a_new_mail_reading(connected: TestClient, dns: FakeDns) -> None:
    dns.answers[("example.com", "MX")] = MAIL
    _save(connected, "example.com")

    assert _save(connected, "example.org")["mail_records"] == []


def test_put_custom_domain_refuses_another_sites_domain(sites: TwoSiteOwners, db: Session, dns: FakeDns) -> None:
    for owner in (sites.landing, sites.customer):
        with use_site(owner.site.id):
            set_publish_target(db, owner="studio", repo=f"site-{owner.site.id}")
    _save(sites.landing.client, "example.com")

    res = sites.customer.client.put(URL, json={"domain": "example.com"})

    assert_api_error(res, resource=RESOURCE, action="update", code="ADMIN_CUSTOM_DOMAIN_TAKEN", status_code=409)
