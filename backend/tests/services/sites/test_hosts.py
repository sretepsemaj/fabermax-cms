from __future__ import annotations

import pytest
from sqlalchemy.orm import Session

from app.models import SiteDomain
from app.services.sites.commands import create_site
from app.services.sites.hosts import (
    normalize_host,
    resolve_site_for_host,
    site_slug_for_host,
)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Wendy.CMS.FaberMax.com", "wendy.cms.fabermax.com"),
        ("wendy.localhost:3000", "wendy.localhost"),
        ("wendy.cms.fabermax.com.", "wendy.cms.fabermax.com"),
        ("a.localhost, proxy.internal", "a.localhost"),
        ("[::1]:4000", "[::1]"),
        ("", ""),
    ],
)
def test_normalize_host(raw: str, expected: str) -> None:
    assert normalize_host(raw) == expected


@pytest.mark.parametrize(
    ("host", "slug"),
    [
        ("wendy-foster-creative.cms.fabermax.com", "wendy-foster-creative"),
        ("wendy-foster-creative.localhost", "wendy-foster-creative"),
        ("cms.fabermax.com", None),
        ("localhost", None),
        # Only one label in front of the base domain names a site.
        ("a.b.cms.fabermax.com", None),
        ("wendyfostercreative.com", None),
        ("evilcms.fabermax.com", None),
    ],
)
def test_site_slug_for_host(host: str, slug: str | None) -> None:
    assert site_slug_for_host(host) == slug


def test_site_address_picks_the_site_by_slug(db: Session) -> None:
    create_site(db, name="Wendy Foster Creative")
    other = create_site(db, name="FaberMax")

    assert resolve_site_for_host(db, "fabermax.cms.fabermax.com") == other
    assert resolve_site_for_host(db, "fabermax.localhost:3000") == other


def test_site_address_with_an_unknown_slug_names_no_site(db: Session) -> None:
    create_site(db, name="Wendy Foster Creative")

    assert resolve_site_for_host(db, "nobody.cms.fabermax.com") is None


def test_registered_domain_picks_its_site(db: Session) -> None:
    create_site(db, name="Wendy Foster Creative")
    other = create_site(db, name="FaberMax")
    db.add(SiteDomain(site_id=other.id, hostname="www.example.org"))
    db.commit()

    assert resolve_site_for_host(db, "www.example.org:443") == other


@pytest.mark.parametrize("host", ["cms.fabermax.com", "localhost:3000", "127.0.0.1:4000", ""])
def test_any_other_host_gets_the_default_site(db: Session, host: str) -> None:
    first = create_site(db, name="Wendy Foster Creative")
    create_site(db, name="FaberMax")

    assert resolve_site_for_host(db, host) == first
