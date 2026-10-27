from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.support.api import assert_api_error, assert_api_success
from tests.support.helpers.custom_domain import MAIL, RESOURCE, URL, install_fake_dns
from tests.support.helpers.export import set_publish_target


def test_delete_custom_domain_requires_admin(client: TestClient) -> None:
    res = client.delete(URL)

    assert_api_error(res, resource="admin.auth", action="get", code="ADMIN_AUTH_UNAUTHORIZED", status_code=401)


def test_delete_custom_domain_clears_the_domain_and_its_mail_reading(
    admin_client: TestClient, db: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    install_fake_dns(monkeypatch).answers[("example.com", "MX")] = MAIL
    set_publish_target(db, owner="studio", repo="studio-site")
    admin_client.put(URL, json={"domain": "example.com"})

    res = admin_client.delete(URL)

    domain = assert_api_success(res, resource=RESOURCE, action="delete")["data"]["custom_domain"]
    assert (domain["domain"], domain["mail_records"]) == (None, None)


def test_delete_custom_domain_without_a_repository_changes_nothing(admin_client: TestClient) -> None:
    res = admin_client.delete(URL)

    assert assert_api_success(res, resource=RESOURCE, action="delete")["data"]["custom_domain"]["domain"] is None
