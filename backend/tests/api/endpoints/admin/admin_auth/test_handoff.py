from __future__ import annotations

from datetime import timedelta
from urllib.parse import parse_qs, urlsplit

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete, update
from sqlalchemy.orm import Session

from app.main import app
from app.models import AdminLoginHandoff, AdminUser, Site, SiteMembership
from app.services.sites.commands import create_site
from app.utils.time import utc_now
from tests.support.api import assert_api_error, assert_api_success
from tests.support.helpers.sites import add_site_user, logged_in_client
from tests.support.payloads.admin_auth import SESSION_COOKIE

SITES_URL = "/api/admin/v1/auth/sites"
HANDOFF_URL = "/api/admin/v1/auth/handoff"
REDEEM_URL = "/api/admin/v1/auth/handoff/redeem"
RESOURCE = "admin.auth"
# The app's own address in local development.
APP = "http://localhost:3000"
# The live app's address, as the web server in front of it reports it.
LIVE_APP = {"X-Forwarded-Host": "cms.fabermax.com", "X-Forwarded-Proto": "https"}
WAIT_FOR_CERTIFICATE = "app.api.endpoints.admin.admin_auth.wait_for_certificate"


@pytest.fixture
def wendy_site(db: Session) -> Site:
    create_site(db, name="FaberMax")
    return create_site(db, name="Wendy Foster Creative")


def _on_app(email: str) -> TestClient:
    return logged_in_client(email, base_url=APP)


def _handoff_code(client: TestClient, slug: str) -> tuple[str, str]:
    res = client.post(HANDOFF_URL, json={"site_slug": slug})
    url = assert_api_success(res, resource=RESOURCE, action="create")["data"]["redirect_url"]
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}", parse_qs(parts.query)["code"][0]


def _redeem(site_url: str, code: str) -> TestClient:
    client = TestClient(app, base_url=site_url)
    client.post(REDEEM_URL, json={"code": code})
    return client


# Which sites


def test_owner_sees_their_site_and_its_address(db: Session, wendy_site: Site) -> None:
    add_site_user(db, "wendy@example.com", site=wendy_site)

    res = _on_app("wendy@example.com").get(SITES_URL)

    items = assert_api_success(res, resource=RESOURCE, action="list")["data"]["items"]
    assert items == [
        {
            "slug": "wendy-foster-creative",
            "name": "Wendy Foster Creative",
            "role": "owner",
            "address": "wendy-foster-creative.localhost:3000",
            "admin_url": "http://wendy-foster-creative.localhost:3000/admin",
            "current": False,
            "stage": "customer",
        }
    ]


def test_site_address_follows_the_apps_domain_and_scheme(db: Session, wendy_site: Site) -> None:
    add_site_user(db, "wendy@example.com", site=wendy_site)
    client = _on_app("wendy@example.com")

    res = client.get(SITES_URL, headers={"X-Forwarded-Host": "cms.fabermax.com", "X-Forwarded-Proto": "https"})

    item = assert_api_success(res, resource=RESOURCE, action="list")["data"]["items"][0]
    assert item["admin_url"] == "https://wendy-foster-creative.cms.fabermax.com/admin"


def test_site_list_marks_the_site_whose_address_is_in_use(db: Session, wendy_site: Site) -> None:
    add_site_user(db, "wendy@example.com", site=wendy_site)
    client = logged_in_client("wendy@example.com", base_url="http://wendy-foster-creative.localhost:3000")

    items = client.get(SITES_URL).json()["data"]["items"]

    assert [item["current"] for item in items] == [True]


def test_operator_sees_every_site(db: Session, wendy_site: Site) -> None:
    add_site_user(db, "operator@example.com", operator=True)

    items = _on_app("operator@example.com").get(SITES_URL).json()["data"]["items"]

    assert [(item["slug"], item["role"]) for item in items] == [
        ("fabermax", "operator"),
        ("wendy-foster-creative", "operator"),
    ]


def test_site_list_requires_a_session(client: TestClient) -> None:
    res = client.get(SITES_URL)

    assert_api_error(res, resource="admin.auth", action="get", code="ADMIN_AUTH_UNAUTHORIZED", status_code=401)


# The handoff


def test_handoff_logs_the_user_in_on_the_sites_own_address(db: Session, wendy_site: Site) -> None:
    add_site_user(db, "wendy@example.com", site=wendy_site)

    site_url, code = _handoff_code(_on_app("wendy@example.com"), wendy_site.slug)
    assert site_url == "http://wendy-foster-creative.localhost:3000"
    site_client = TestClient(app, base_url=site_url)
    res = site_client.post(REDEEM_URL, json={"code": code})

    body = assert_api_success(res, resource=RESOURCE, action="login")
    assert body["data"]["user"]["email"] == "wendy@example.com"
    assert res.cookies.get(SESSION_COOKIE)
    pages = site_client.get("/api/admin/v1/pages")
    assert_api_success(pages, resource="admin.pages", action="list")


def test_handoff_code_works_only_once(db: Session, wendy_site: Site) -> None:
    add_site_user(db, "wendy@example.com", site=wendy_site)
    site_url, code = _handoff_code(_on_app("wendy@example.com"), wendy_site.slug)
    _redeem(site_url, code)

    res = TestClient(app, base_url=site_url).post(REDEEM_URL, json={"code": code})

    assert_api_error(res, resource=RESOURCE, action="login", code="ADMIN_HANDOFF_INVALID", status_code=401)


def test_expired_handoff_code_is_refused(db: Session, wendy_site: Site) -> None:
    add_site_user(db, "wendy@example.com", site=wendy_site)
    site_url, code = _handoff_code(_on_app("wendy@example.com"), wendy_site.slug)
    db.execute(update(AdminLoginHandoff).values(expires_at=utc_now() - timedelta(seconds=1)))
    db.commit()

    res = TestClient(app, base_url=site_url).post(REDEEM_URL, json={"code": code})

    assert_api_error(res, resource=RESOURCE, action="login", code="ADMIN_HANDOFF_INVALID", status_code=401)


@pytest.mark.parametrize(
    "address",
    ["http://fabermax.localhost:3000", "http://localhost:3000", "http://nobody.localhost:3000"],
)
def test_handoff_code_is_refused_on_any_other_address(db: Session, wendy_site: Site, address: str) -> None:
    add_site_user(db, "operator@example.com", operator=True)
    site_url, code = _handoff_code(_on_app("operator@example.com"), wendy_site.slug)

    res = TestClient(app, base_url=address).post(REDEEM_URL, json={"code": code})

    assert_api_error(res, resource=RESOURCE, action="login", code="ADMIN_HANDOFF_INVALID", status_code=401)
    # The failed attempt spent the code.
    again = TestClient(app, base_url=site_url).post(REDEEM_URL, json={"code": code})
    assert again.status_code == 401


def test_handoff_is_refused_for_a_site_the_user_may_not_open(db: Session, wendy_site: Site) -> None:
    add_site_user(db, "someone@example.com")

    res = _on_app("someone@example.com").post(HANDOFF_URL, json={"site_slug": wendy_site.slug})

    assert_api_error(res, resource=RESOURCE, action="create", code="SITE_NOT_FOUND", status_code=404)


def test_handoff_requires_a_session(client: TestClient, wendy_site: Site) -> None:
    res = client.post(HANDOFF_URL, json={"site_slug": wendy_site.slug})

    assert_api_error(res, resource="admin.auth", action="get", code="ADMIN_AUTH_UNAUTHORIZED", status_code=401)


def test_handoff_is_refused_once_the_user_is_deactivated(db: Session, wendy_site: Site) -> None:
    user = add_site_user(db, "wendy@example.com", site=wendy_site)
    site_url, code = _handoff_code(_on_app("wendy@example.com"), wendy_site.slug)
    db.execute(update(AdminUser).where(AdminUser.id == user.id).values(is_active=False))
    db.commit()

    res = TestClient(app, base_url=site_url).post(REDEEM_URL, json={"code": code})

    assert res.status_code == 401, res.text


def test_handoff_is_refused_once_the_membership_is_removed(db: Session, wendy_site: Site) -> None:
    add_site_user(db, "wendy@example.com", site=wendy_site)
    site_url, code = _handoff_code(_on_app("wendy@example.com"), wendy_site.slug)
    db.execute(delete(SiteMembership))
    db.commit()

    res = TestClient(app, base_url=site_url).post(REDEEM_URL, json={"code": code})

    assert res.status_code == 401, res.text


def test_unknown_handoff_code_is_refused(wendy_site: Site) -> None:
    res = TestClient(app, base_url="http://wendy-foster-creative.localhost:3000").post(
        REDEEM_URL, json={"code": "made-up"}
    )

    assert_api_error(res, resource=RESOURCE, action="login", code="ADMIN_HANDOFF_INVALID", status_code=401)


def test_https_handoff_waits_for_the_sites_certificate(
    db: Session, wendy_site: Site, monkeypatch: pytest.MonkeyPatch
) -> None:
    add_site_user(db, "wendy@example.com", site=wendy_site)
    waited: list[str] = []
    monkeypatch.setattr(WAIT_FOR_CERTIFICATE, waited.append)
    client = _on_app("wendy@example.com")

    client.post(HANDOFF_URL, json={"site_slug": wendy_site.slug}, headers=LIVE_APP)

    assert waited == ["wendy-foster-creative.cms.fabermax.com"]


def test_http_handoff_does_not_wait_for_a_certificate(
    db: Session, wendy_site: Site, monkeypatch: pytest.MonkeyPatch
) -> None:
    add_site_user(db, "wendy@example.com", site=wendy_site)
    waited: list[str] = []
    monkeypatch.setattr(WAIT_FOR_CERTIFICATE, waited.append)

    _handoff_code(_on_app("wendy@example.com"), wendy_site.slug)

    assert waited == []


# Logging out


def test_logging_out_on_a_site_ends_the_whole_sign_in(db: Session, wendy_site: Site) -> None:
    add_site_user(db, "operator@example.com", operator=True)
    app_client = _on_app("operator@example.com")
    wendy = _redeem(*_handoff_code(app_client, wendy_site.slug))
    fabermax = _redeem(*_handoff_code(app_client, "fabermax"))
    other_device = _on_app("operator@example.com")

    res = wendy.post("/api/admin/v1/auth/logout")

    assert_api_success(res, resource=RESOURCE, action="logout")
    for client in (wendy, fabermax, app_client):
        assert client.get("/api/admin/v1/auth/me").status_code == 401
    # Another device signed in on its own and stays logged in.
    assert other_device.get("/api/admin/v1/auth/me").status_code == 200


def test_logging_out_on_the_app_address_ends_the_site_sessions_too(db: Session, wendy_site: Site) -> None:
    add_site_user(db, "wendy@example.com", site=wendy_site)
    app_client = _on_app("wendy@example.com")
    wendy = _redeem(*_handoff_code(app_client, wendy_site.slug))

    app_client.post("/api/admin/v1/auth/logout")

    assert wendy.get("/api/admin/v1/pages").status_code == 401
