from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.support.api import assert_api_error, assert_api_success
from tests.support.helpers.custom_domain import (
    MAIL,
    RESOURCE,
    URL,
    FakeDns,
    install_fake_dns,
)
from tests.support.helpers.export import set_publish_target

CHECK_URL = f"{URL}/check"


@pytest.fixture
def dns(monkeypatch: pytest.MonkeyPatch) -> FakeDns:
    return install_fake_dns(monkeypatch)


@pytest.fixture
def with_domain(admin_client: TestClient, db: Session, dns: FakeDns) -> TestClient:
    dns.answers[("example.com", "MX")] = MAIL
    set_publish_target(db, owner="studio", repo="studio-site")
    assert_api_success(admin_client.put(URL, json={"domain": "example.com"}), resource=RESOURCE, action="update")
    return admin_client


def _check(client: TestClient) -> dict:
    return assert_api_success(client.post(CHECK_URL), resource=RESOURCE, action="status")["data"]["result"]


def test_check_custom_domain_requires_admin(client: TestClient) -> None:
    res = client.post(CHECK_URL)

    assert_api_error(res, resource="admin.auth", action="get", code="ADMIN_AUTH_UNAUTHORIZED", status_code=401)


def test_check_without_a_domain_returns_409(admin_client: TestClient, db: Session) -> None:
    set_publish_target(db, owner="studio", repo="studio-site")

    res = admin_client.post(CHECK_URL)

    assert_api_error(res, resource=RESOURCE, action="status", code="ADMIN_CUSTOM_DOMAIN_MISSING", status_code=409)


def test_check_is_ready_when_dns_points_to_github(with_domain: TestClient, dns: FakeDns) -> None:
    dns.point_to_github("example.com")

    result = _check(with_domain)

    assert result["ready"] is True
    assert "Enforce HTTPS" in result["message"]


def test_check_lists_what_is_still_missing(with_domain: TestClient, dns: FakeDns) -> None:
    dns.apexes.add("example.com")

    result = _check(with_domain)

    assert result["ready"] is False
    assert [(record["name"], record["type"], record["ok"]) for record in result["records"]] == [
        ("example.com", "A", False),
        ("www.example.com", "CNAME", False),
    ]


def test_check_warns_when_the_move_changed_the_email_records(with_domain: TestClient, dns: FakeDns) -> None:
    dns.point_to_github("example.com")
    dns.answers[("example.com", "MX")] = []

    mail = _check(with_domain)["mail"]

    assert (mail["status"], mail["before"], mail["now"]) == ("changed", MAIL, [])
    assert "bounce" in mail["message"]


def test_check_takes_the_first_mail_reading_when_saving_could_not(
    admin_client: TestClient, db: Session, dns: FakeDns
) -> None:
    dns.answers[("example.com", "MX")] = None
    set_publish_target(db, owner="studio", repo="studio-site")
    admin_client.put(URL, json={"domain": "example.com"})
    dns.answers[("example.com", "MX")] = MAIL

    _check(admin_client)

    assert admin_client.get(URL).json()["data"]["custom_domain"]["mail_records"] == MAIL
