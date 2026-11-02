from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import Site
from tests.support.helpers.sites import TwoSiteOwners, add_site_user, logged_in_client


def _stage_url(site: Site) -> str:
    return f"/api/admin/v1/sites/{site.slug}/stage"


def _operator(db: Session):
    add_site_user(db, "ops@fabermax.com", operator=True)
    return logged_in_client("ops@fabermax.com")


def test_an_operator_marks_a_site_as_a_demo(sites: TwoSiteOwners, db: Session) -> None:
    res = _operator(db).put(_stage_url(sites.customer.site), json={"stage": "demo"})

    assert res.status_code == 200, res.text
    assert res.json()["data"] == {"slug": sites.customer.site.slug, "stage": "demo"}
    db.refresh(sites.customer.site)
    assert sites.customer.site.stage == "demo"


def test_an_owner_may_not_change_their_sites_stage(sites: TwoSiteOwners) -> None:
    res = sites.customer.client.put(_stage_url(sites.customer.site), json={"stage": "customer"})

    assert res.status_code == 403
    assert res.json()["error"]["code"] == "SITE_STAGE_OPERATOR_ONLY"


def test_an_unknown_stage_is_refused(sites: TwoSiteOwners, db: Session) -> None:
    res = _operator(db).put(_stage_url(sites.customer.site), json={"stage": "maybe"})

    assert res.status_code == 422


def test_a_stage_for_an_unknown_site_is_not_found(db: Session) -> None:
    res = _operator(db).put("/api/admin/v1/sites/nobody/stage", json={"stage": "demo"})

    assert res.status_code == 404


def test_the_site_list_shows_each_sites_stage(sites: TwoSiteOwners, db: Session) -> None:
    sites.customer.site.stage = "said_no"
    db.commit()

    items = _operator(db).get("/api/admin/v1/auth/sites").json()["data"]["items"]

    assert {item["slug"]: item["stage"] for item in items} == {
        sites.landing.site.slug: "customer",
        sites.customer.site.slug: "said_no",
    }


# Demo links


def test_an_operator_makes_a_demo_link_on_the_sites_address(sites: TwoSiteOwners, db: Session) -> None:
    sites.customer.site.stage = "demo"
    db.commit()

    res = _operator(db).post(f"/api/admin/v1/sites/{sites.customer.site.slug}/demo-link", json={"email": "owner@example.com"})

    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert data["email"] == "owner@example.com"
    assert data["url"].startswith(f"http://{sites.customer.site.slug}.cms.fabermax.com/admin/demo?email=owner%40example.com&invite_token=")


def test_an_owner_may_not_make_a_demo_link(sites: TwoSiteOwners, db: Session) -> None:
    sites.customer.site.stage = "demo"
    db.commit()

    res = sites.customer.client.post(f"/api/admin/v1/sites/{sites.customer.site.slug}/demo-link", json={"email": "a@example.com"})

    assert res.status_code == 403
