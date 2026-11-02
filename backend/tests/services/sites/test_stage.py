from __future__ import annotations

import pytest
from sqlalchemy.orm import Session

from app.services.sites.context import use_site
from app.services.sites.stage import may_go_public
from tests.support.helpers.export import set_publish_target
from tests.support.helpers.sites import TwoSiteOwners


def _mark(db: Session, sites: TwoSiteOwners, stage: str) -> None:
    sites.customer.site.stage = stage
    db.commit()


def test_a_new_site_is_a_customer_site(sites: TwoSiteOwners) -> None:
    assert sites.customer.site.stage == "customer"


@pytest.mark.parametrize(("stage", "public"), [("customer", True), ("demo", False), ("said_no", False)])
def test_only_a_customer_site_may_go_public(sites: TwoSiteOwners, db: Session, stage: str, public: bool) -> None:
    _mark(db, sites, stage)

    with use_site(sites.customer.site.id):
        assert may_go_public(db) is public


def test_a_demo_site_may_not_connect_a_repository(sites: TwoSiteOwners, db: Session) -> None:
    _mark(db, sites, "demo")

    res = sites.customer.client.put("/api/admin/v1/export/repository", json={"repository": "wendy/site"})

    assert res.status_code == 409
    assert res.json()["error"]["code"] == "SITE_NOT_PUBLIC_YET"


def test_a_demo_site_may_not_take_a_custom_domain(sites: TwoSiteOwners, db: Session) -> None:
    with use_site(sites.customer.site.id):
        set_publish_target(db, owner="wendy", repo="site")
    _mark(db, sites, "said_no")

    res = sites.customer.client.put("/api/admin/v1/custom-domain", json={"domain": "wendyfoster.com"})

    assert res.status_code == 409
    assert res.json()["error"]["code"] == "SITE_NOT_PUBLIC_YET"


def test_publishing_a_demo_site_is_blocked_first(sites: TwoSiteOwners, db: Session) -> None:
    _mark(db, sites, "demo")

    result = sites.customer.client.post("/api/admin/v1/export/publish").json()["data"]["result"]

    assert result["status"] == "blocked"
    assert result["message"].startswith("This is a demo site.")
