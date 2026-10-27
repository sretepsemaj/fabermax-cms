from __future__ import annotations

from dataclasses import dataclass

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Site, SiteDomain
from app.services.sites.commands import create_site
from tests.support.api import assert_api_error, assert_api_success
from tests.support.helpers.sites import add_site_user, logged_in_client, on_site
from tests.support.payloads.cms_pages import ADMIN_PAGES_URL, page_payload

PUBLIC_PAGES_URL = "/api/public/v1/pages"


@dataclass
class TwoSites:
    # The first site is the default site: what a bare address such as
    # localhost or cms.fabermax.com shows.
    landing: Site
    customer: Site


@pytest.fixture
def sites(db: Session) -> TwoSites:
    return TwoSites(
        landing=create_site(db, name="FaberMax"),
        customer=create_site(db, name="Wendy Foster Creative"),
    )


def _page_paths(res_json: dict) -> set[str]:
    return {page["path"] for page in res_json["data"]["items"]}


# Admin and Orion routes


def test_member_opens_their_site_on_its_address(db: Session, sites: TwoSites) -> None:
    add_site_user(db, "wendy@example.com", site=sites.customer)
    client = logged_in_client("wendy@example.com")

    res = client.get(ADMIN_PAGES_URL, headers=on_site(sites.customer))

    assert_api_success(res, resource="admin.pages", action="list")


def test_member_gets_not_found_on_another_sites_address(db: Session, sites: TwoSites) -> None:
    add_site_user(db, "wendy@example.com", site=sites.customer)
    client = logged_in_client("wendy@example.com")

    res = client.get(ADMIN_PAGES_URL, headers=on_site(sites.landing))

    assert_api_error(res, resource="admin.pages", action="list", code="SITE_NOT_FOUND", status_code=404)


def test_member_gets_not_found_on_a_bare_address_of_a_site_they_do_not_own(
    db: Session, sites: TwoSites
) -> None:
    # A bare address falls back to the default site, and access is still checked.
    add_site_user(db, "wendy@example.com", site=sites.customer)
    client = logged_in_client("wendy@example.com")

    res = client.get(ADMIN_PAGES_URL)

    assert_api_error(res, resource="admin.pages", action="list", code="SITE_NOT_FOUND", status_code=404)


def test_unknown_site_address_is_not_found(db: Session, sites: TwoSites) -> None:
    add_site_user(db, "operator@example.com", operator=True)
    client = logged_in_client("operator@example.com")

    res = client.get(ADMIN_PAGES_URL, headers={"X-Forwarded-Host": "nobody.cms.fabermax.com"})

    assert_api_error(res, resource="admin.pages", action="list", code="SITE_NOT_FOUND", status_code=404)


def test_operator_opens_every_site(db: Session, sites: TwoSites) -> None:
    add_site_user(db, "operator@example.com", operator=True)
    client = logged_in_client("operator@example.com")

    for site in (sites.landing, sites.customer):
        res = client.get(ADMIN_PAGES_URL, headers=on_site(site))
        assert_api_success(res, resource="admin.pages", action="list")


def test_anonymous_admin_request_is_unauthorized(client: TestClient, sites: TwoSites) -> None:
    res = client.get(ADMIN_PAGES_URL, headers=on_site(sites.customer))

    assert_api_error(res, resource="admin.auth", action="get", code="ADMIN_AUTH_UNAUTHORIZED", status_code=401)


def test_the_address_decides_which_sites_data_a_request_works_on(db: Session, sites: TwoSites) -> None:
    add_site_user(db, "operator@example.com", operator=True)
    client = logged_in_client("operator@example.com")

    created = client.post(ADMIN_PAGES_URL, json=page_payload("/studio"), headers=on_site(sites.customer))
    assert_api_success(created, resource="admin.pages", action="create", status_code=201)

    customer_pages = client.get(ADMIN_PAGES_URL, headers=on_site(sites.customer)).json()
    landing_pages = client.get(ADMIN_PAGES_URL, headers=on_site(sites.landing)).json()
    assert "/studio" in _page_paths(customer_pages)
    assert "/studio" not in _page_paths(landing_pages)


def test_host_header_picks_the_site_without_a_proxy(db: Session, sites: TwoSites) -> None:
    add_site_user(db, "wendy@example.com", site=sites.customer)
    client = logged_in_client("wendy@example.com", base_url=f"http://{sites.customer.slug}.localhost")

    res = client.get(ADMIN_PAGES_URL)

    assert_api_success(res, resource="admin.pages", action="list")


def test_a_login_on_one_sites_address_is_not_sent_to_another(db: Session, sites: TwoSites) -> None:
    add_site_user(db, "operator@example.com", operator=True)
    client = logged_in_client("operator@example.com", base_url=f"http://{sites.customer.slug}.localhost")

    res = client.get(f"http://{sites.landing.slug}.localhost{ADMIN_PAGES_URL}")

    assert_api_error(res, resource="admin.auth", action="get", code="ADMIN_AUTH_UNAUTHORIZED", status_code=401)


def test_registered_domain_picks_its_site(db: Session, sites: TwoSites) -> None:
    db.add(SiteDomain(site_id=sites.customer.id, hostname="www.example.org"))
    db.commit()
    add_site_user(db, "wendy@example.com", site=sites.customer)
    client = logged_in_client("wendy@example.com")

    res = client.get(ADMIN_PAGES_URL, headers={"X-Forwarded-Host": "www.example.org"})

    assert_api_success(res, resource="admin.pages", action="list")


# Public routes


def test_landing_site_pages_are_open_to_everyone(client: TestClient, sites: TwoSites) -> None:
    res = client.get(PUBLIC_PAGES_URL, headers=on_site(sites.landing))

    assert_api_success(res, resource="public.pages", action="list")


def test_customer_site_pages_ask_an_anonymous_visitor_to_log_in(client: TestClient, sites: TwoSites) -> None:
    res = client.get(PUBLIC_PAGES_URL, headers=on_site(sites.customer))

    assert_api_error(res, resource="public.pages", action="list", code="SITE_LOGIN_REQUIRED", status_code=401)


def test_customer_site_pages_are_not_found_for_another_sites_member(db: Session, sites: TwoSites) -> None:
    other = create_site(db, name="Someone Else")
    add_site_user(db, "someone@example.com", site=other)
    client = logged_in_client("someone@example.com")

    res = client.get(PUBLIC_PAGES_URL, headers=on_site(sites.customer))

    assert_api_error(res, resource="public.pages", action="list", code="SITE_NOT_FOUND", status_code=404)


def test_member_sees_only_their_own_sites_pages(db: Session, sites: TwoSites) -> None:
    add_site_user(db, "operator@example.com", operator=True)
    operator = logged_in_client("operator@example.com")
    operator.post(ADMIN_PAGES_URL, json=page_payload("/studio"), headers=on_site(sites.customer))
    operator.post(ADMIN_PAGES_URL, json=page_payload("/pricing"), headers=on_site(sites.landing))
    add_site_user(db, "wendy@example.com", site=sites.customer)
    client = logged_in_client("wendy@example.com")

    res = client.get(PUBLIC_PAGES_URL, headers=on_site(sites.customer))

    body = assert_api_success(res, resource="public.pages", action="list")
    assert _page_paths(body) == {"/studio"}


def test_unknown_site_address_has_no_public_pages(client: TestClient, sites: TwoSites) -> None:
    res = client.get(PUBLIC_PAGES_URL, headers={"X-Forwarded-Host": "nobody.localhost:3000"})

    assert_api_error(res, resource="public.pages", action="list", code="SITE_NOT_FOUND", status_code=404)
