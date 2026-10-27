from __future__ import annotations

import pytest
from sqlalchemy.orm import Session

from app.services.errors import DomainError
from app.services.sites.commands import MAX_SLUG_LENGTH, RESERVED_SLUGS, create_site


@pytest.mark.parametrize("slug", sorted(RESERVED_SLUGS))
def test_reserved_slugs_are_refused(db: Session, slug: str) -> None:
    with pytest.raises(DomainError) as exc:
        create_site(db, name="Anything", slug=slug)

    assert exc.value.code == "SITE_SLUG_RESERVED"


def test_a_name_that_slugifies_to_a_reserved_slug_is_refused(db: Session) -> None:
    with pytest.raises(DomainError):
        create_site(db, name="  Admin ")


def test_slugs_fit_one_dns_label_even_with_a_suffix(db: Session) -> None:
    name = "A very long studio name " * 6
    first = create_site(db, name=name)
    second = create_site(db, name=name)

    assert len(first.slug) <= MAX_SLUG_LENGTH
    assert len(second.slug) <= MAX_SLUG_LENGTH
    assert second.slug == f"{first.slug}-2"
    assert not first.slug.endswith("-")
