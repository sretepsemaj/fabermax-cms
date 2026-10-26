from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models import AdminUser, Site, SiteMembership
from app.services.auth._passwords import make_password_hash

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


def logged_in_client(email: str, *, base_url: str = "http://testserver") -> TestClient:
    client = TestClient(app, base_url=base_url)
    res = client.post("/api/admin/v1/auth/login", json={"email": email, "password": SITE_USER_PASSWORD})
    assert res.status_code == 200, res.text
    return client


def on_site(site: Site) -> dict[str, str]:
    """Headers for a request made on the site's own address, as the frontend forwards it."""
    return {"X-Forwarded-Host": f"{site.slug}.localhost:3000"}
