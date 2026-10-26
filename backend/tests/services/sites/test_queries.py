from __future__ import annotations

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Site
from app.services.sites import queries
from app.services.sites.commands import create_site
from app.services.sites.queries import get_default_site


def test_new_installation_gets_a_default_site(db: Session) -> None:
    assert db.execute(select(func.count(Site.id))).scalar_one() == 0

    site = get_default_site(db)

    assert (site.name, site.slug) == ("My Site", "my-site")
    assert len(site.public_id) == 36


def test_default_site_is_the_first_site(db: Session) -> None:
    first = create_site(db, name="Wendy Foster Creative")
    create_site(db, name="FaberMax")

    assert get_default_site(db).id == first.id


def test_cms_default_site_picks_a_site_by_slug(db: Session, monkeypatch: pytest.MonkeyPatch) -> None:
    create_site(db, name="Wendy Foster Creative")
    fabermax = create_site(db, name="FaberMax")
    monkeypatch.setattr(queries, "DEFAULT_SITE_SLUG", "fabermax")

    assert get_default_site(db).id == fabermax.id


def test_cms_default_site_naming_no_site_is_an_error(db: Session, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(queries, "DEFAULT_SITE_SLUG", "missing")

    with pytest.raises(LookupError, match="missing"):
        get_default_site(db)


def test_site_slugs_stay_unique(db: Session) -> None:
    first = create_site(db, name="Studio")
    second = create_site(db, name="Studio")

    assert (first.slug, second.slug) == ("studio", "studio-2")
