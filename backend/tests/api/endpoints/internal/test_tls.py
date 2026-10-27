from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import SiteDomain
from app.services.sites.commands import create_site

URL = "/internal/tls-allowed"


@pytest.fixture
def wendy(db: Session) -> None:
    site = create_site(db, name="Wendy Foster Creative")
    db.add(SiteDomain(site_id=site.id, hostname="www.wendyfostercreative.com"))
    db.commit()


@pytest.mark.parametrize(
    "domain",
    ["cms.fabermax.com", "wendy-foster-creative.cms.fabermax.com", "WWW.WendyFosterCreative.com"],
)
def test_addresses_the_installation_serves_get_a_certificate(client: TestClient, wendy: None, domain: str) -> None:
    res = client.get(URL, params={"domain": domain})

    assert (res.status_code, res.json()) == (200, {"allowed": True})


@pytest.mark.parametrize(
    "domain",
    ["nobody.cms.fabermax.com", "a.b.cms.fabermax.com", "fabermax.com", "example.org", ""],
)
def test_any_other_address_is_refused(client: TestClient, wendy: None, domain: str) -> None:
    assert client.get(URL, params={"domain": domain}).status_code == 404
