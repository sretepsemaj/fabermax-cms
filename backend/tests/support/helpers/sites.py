from __future__ import annotations

from dataclasses import dataclass

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models import AdminUser, Site, SiteMembership
from app.services.auth._passwords import make_password_hash
from app.services.sites.commands import create_site

SITE_USER_PASSWORD = "site-user-password-1"


def add_site_user(
    db: Session,
    email: str,
    *,
    site: Site | None = None,
    role: str = "owner",
    operator: bool = False,
) -> AdminUser:
    """An active user, with a membership on `site` when one is given."""
    user = AdminUser(
        username=email,
        email=email,
        password_hash=make_password_hash(SITE_USER_PASSWORD, iterations=1000),
        is_active=True,
        is_platform_operator=operator,
    )
    db.add(user)
    db.flush()
    if site is not None:
        db.add(SiteMembership(site_id=site.id, admin_user_id=user.id, role=role))
    db.commit()
    return user


def logged_in_client(
    email: str, *, base_url: str = "http://testserver", headers: dict[str, str] | None = None
) -> TestClient:
    client = TestClient(app, base_url=base_url, headers=headers)
    res = client.post("/api/admin/v1/auth/login", json={"email": email, "password": SITE_USER_PASSWORD})
    assert res.status_code == 200, res.text
    return client


def on_site(site: Site) -> dict[str, str]:
    """Headers for a request made on the site's own address, as the frontend forwards it."""
    return {"X-Forwarded-Host": f"{site.slug}.localhost:3000"}


@dataclass
class SiteOwner:
    site: Site
    # Logged in as the site's owner; every request is made on the site's address.
    client: TestClient


@dataclass
class TwoSiteOwners:
    # The default site, which a bare address shows; its public pages are open.
    landing: SiteOwner
    # A customer's site; its public pages are only for its members.
    customer: SiteOwner


def two_site_owners(db: Session) -> TwoSiteOwners:
    """Two sites, each with its own owner working on its own address."""
    owners = []
    for name, email in (("FaberMax", "aaron@example.com"), ("Wendy Foster Creative", "wendy@example.com")):
        site = create_site(db, name=name)
        add_site_user(db, email, site=site)
        owners.append(SiteOwner(site=site, client=logged_in_client(email, headers=on_site(site))))
    return TwoSiteOwners(landing=owners[0], customer=owners[1])
