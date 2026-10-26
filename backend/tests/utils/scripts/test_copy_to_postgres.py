from __future__ import annotations

from pathlib import Path

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.db.migrate import upgrade_connection_to_head
from app.models import AdminUser, CmsPage, Site, SiteMembership
from app.schemas.cms_pages import CmsPageCreate
from app.services.auth._passwords import make_password_hash
from app.services.cms_pages.commands import create_admin_page_db
from app.services.sites.context import use_site
from app.services.sites.setup import create_new_site
from app.utils.scripts.copy_to_postgres import CopyRefused, copy_database, main
from tests.support.db import ON_POSTGRES, POSTGRES_TEST_URL
from tests.support.payloads.cms_pages import page_payload

postgres_only = pytest.mark.skipif(not ON_POSTGRES, reason="needs CMS_TEST_DATABASE_URL (make test-postgres)")


def _sqlite_source(path: Path) -> str:
    """A small SQLite CMS database at the latest revision: two sites, a page, an owner."""
    url = f"sqlite:///{path}"
    engine = create_engine(url)
    with engine.begin() as connection:
        upgrade_connection_to_head(connection)
    with Session(engine) as db:
        first = create_new_site(db, name="Wendy Foster Creative")
        create_new_site(db, name="FaberMax")
        with use_site(first.id):
            create_admin_page_db(db, CmsPageCreate.model_validate(page_payload("/about")))
        user = AdminUser(username="wendy@example.com", email="wendy@example.com",
                         password_hash=make_password_hash("pw-123456789", iterations=1000), is_active=True)
        db.add(user)
        db.flush()
        db.add(SiteMembership(site_id=first.id, admin_user_id=user.id, role="owner"))
        db.commit()
    engine.dispose()
    return url


def test_target_must_be_postgres(tmp_path: Path) -> None:
    with pytest.raises(CopyRefused, match="postgresql"):
        copy_database(_sqlite_source(tmp_path / "source.db"), f"sqlite:///{tmp_path / 'other.db'}", apply=True)


def test_script_needs_a_target(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TARGET_DATABASE_URL", raising=False)

    assert main([]) == 2
    assert "TARGET_DATABASE_URL" in capsys.readouterr().err


@postgres_only
def test_dry_run_checks_every_table_and_writes_nothing(db: Session, tmp_path: Path) -> None:
    counts = copy_database(_sqlite_source(tmp_path / "source.db"), POSTGRES_TEST_URL, apply=False)

    assert (counts["sites"], counts["cms_pages"], counts["admin_users"]) == (2, 1, 1)
    assert db.execute(select(func.count()).select_from(Site)).scalar_one() == 0


@postgres_only
def test_apply_copies_rows_and_new_rows_continue_after_them(db: Session, tmp_path: Path) -> None:
    copy_database(_sqlite_source(tmp_path / "source.db"), POSTGRES_TEST_URL, apply=True)

    db.expire_all()
    assert [site.slug for site in db.execute(select(Site).order_by(Site.id)).scalars()] == [
        "wendy-foster-creative",
        "fabermax",
    ]
    page = db.execute(select(CmsPage)).scalar_one()
    assert page.path == "/about" and page.content_json
    with use_site(1):
        created = create_admin_page_db(db, CmsPageCreate.model_validate(page_payload("/contact")))
    assert created["id"] == page.id + 1


@postgres_only
def test_a_target_with_rows_is_refused_untouched(db: Session, tmp_path: Path) -> None:
    create_new_site(db, name="Already Here")

    with pytest.raises(CopyRefused, match="already has rows"):
        copy_database(_sqlite_source(tmp_path / "source.db"), POSTGRES_TEST_URL, apply=True)
    assert db.execute(select(func.count()).select_from(Site)).scalar_one() == 1
