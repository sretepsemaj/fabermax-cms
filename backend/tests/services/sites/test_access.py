from __future__ import annotations

from sqlalchemy.orm import Session

from app.services.sites.access import site_role
from app.services.sites.commands import create_site
from tests.support.helpers.sites import add_site_user


def test_member_gets_their_membership_role(db: Session) -> None:
    site = create_site(db, name="Wendy Foster Creative")
    owner = add_site_user(db, "owner@example.com", site=site)
    editor = add_site_user(db, "editor@example.com", site=site, role="editor")

    assert site_role(db, owner, site.id) == "owner"
    assert site_role(db, editor, site.id) == "editor"


def test_member_of_one_site_has_no_role_on_another(db: Session) -> None:
    site = create_site(db, name="Wendy Foster Creative")
    other = create_site(db, name="FaberMax")
    user = add_site_user(db, "owner@example.com", site=site)

    assert site_role(db, user, other.id) is None


def test_operator_may_work_on_every_site(db: Session) -> None:
    site = create_site(db, name="Wendy Foster Creative")
    operator = add_site_user(db, "operator@example.com", operator=True)

    assert site_role(db, operator, site.id) == "operator"
