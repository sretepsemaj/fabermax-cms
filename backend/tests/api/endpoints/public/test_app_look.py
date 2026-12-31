"""The FaberMax site's look for login, signup and the admin (DES-APP-1, DES-APP-2)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Site
from app.services.sites import queries
from app.services.sites.commands import create_site
from tests.support.api import assert_api_success, assert_status
from tests.support.contracts.footer import assert_footer_contract
from tests.support.contracts.header_nav import assert_header_nav_contract
from tests.support.contracts.site_config import assert_site_config_contract
from tests.support.helpers.sites import TwoSiteOwners, on_site
from tests.support.payloads.cms_pages import create_page, page_payload
from tests.support.payloads.header_nav import HEADER_NAV_UPDATE

URL = "/api/public/v1/app-look"
RESOURCE = "public.app_look"


def _look(client: TestClient, headers: dict[str, str] | None = None) -> dict:
    return assert_api_success(
        client.get(URL, headers=headers), resource=RESOURCE, action="get"
    )["data"]


def test_app_look_needs_no_login_and_has_the_whole_look(
    client: TestClient, db: Session
) -> None:
    create_site(db, name="FaberMax")

    look = _look(client)

    assert set(look) == {"site_config", "header_nav", "footer", "pages"}
    assert_site_config_contract(look["site_config"])
    assert_header_nav_contract(look["header_nav"])
    assert_footer_contract(look["footer"])
    assert look["pages"] == []


# @clause DES-APP-1
def test_every_address_gets_the_fabermax_sites_look(
    client: TestClient, sites: TwoSiteOwners
) -> None:
    landing, customer = sites.landing, sites.customer
    assert (
        landing.client.patch(
            "/api/admin/v1/site-config", json={"identity": {"site_name": "FaberMax"}}
        ).status_code
        == 200
    )
    saved = customer.client.patch(
        "/api/admin/v1/site-config", json={"identity": {"site_name": "Wendy's studio"}}
    )
    assert saved.status_code == 200, saved.text
    saved = customer.client.put(
        "/api/admin/v1/header-nav",
        json={
            **HEADER_NAV_UPDATE,
            "extra_link_label": "Shop",
            "extra_link_href": "/shop",
        },
    )
    assert saved.status_code == 200, saved.text
    create_page(landing.client, page_payload("/how-it-works", title="How it works"))
    create_page(
        landing.client, page_payload("/draft-plan", title="Draft plan", published=False)
    )
    create_page(customer.client, page_payload("/paintings", title="Paintings"))

    # Anonymous on the app's address, anonymous on the customer's private address,
    # and the customer's own logged-in owner: always FaberMax's look.
    looks = [
        _look(client),
        _look(client, on_site(customer.site)),
        _look(customer.client),
        _look(client, {"X-Forwarded-Host": "nobody.localhost:3000"}),
    ]
    for look in looks:
        assert look == looks[0]
        assert look["site_config"]["identity"]["site_name"] == "FaberMax"
        assert look["header_nav"]["extra_link_label"] == ""
        # Published pages only: a draft never reaches the app's frame.
        assert [page["path"] for page in look["pages"]] == ["/how-it-works"]


def test_cms_default_site_picks_the_look(
    client: TestClient, sites: TwoSiteOwners, monkeypatch: pytest.MonkeyPatch
) -> None:
    sites.customer.client.patch(
        "/api/admin/v1/site-config", json={"identity": {"site_name": "Wendy's studio"}}
    )
    monkeypatch.setattr(queries, "DEFAULT_SITE_SLUG", sites.customer.site.slug)

    assert _look(client)["site_config"]["identity"]["site_name"] == "Wendy's studio"


# @clause DES-APP-3
def test_an_installation_without_a_site_is_not_found_and_creates_none(
    client: TestClient, db: Session
) -> None:
    body = assert_status(client.get(URL), 404)

    assert body["error"]["code"] == "APP_LOOK_NOT_FOUND"
    assert db.execute(select(Site)).first() is None


# @clause DES-APP-3
def test_a_default_site_that_does_not_exist_is_not_found(
    client: TestClient, db: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(queries, "DEFAULT_SITE_SLUG", "missing")

    body = assert_status(client.get(URL), 404)
    assert body["ok"] is False
    assert body["error"]["code"] == "APP_LOOK_NOT_FOUND"
    assert body["meta"] == {"resource": RESOURCE, "action": "get", "count": None}
