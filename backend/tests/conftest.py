from __future__ import annotations

import os
import shutil
import tempfile
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from tests.support.db import ON_POSTGRES, POSTGRES_TEST_URL

# Point the app at a throwaway data directory before anything imports `app`.
# app.core.config resolves DATA_DIR and DATABASE_URL at import time, so this
# must run first or tests would write to backend/data/app.db.
_TEST_ROOT = Path(tempfile.mkdtemp(prefix="fabermax-cms-tests-"))
_TEST_DATA_DIR = _TEST_ROOT / "data"
_TEST_DB_PATH = _TEST_DATA_DIR / "test.db"
_TEMPLATE_DB_PATH = _TEST_ROOT / "migrated-template.db"

if ON_POSTGRES and not urlsplit(POSTGRES_TEST_URL).path.rstrip("/").endswith("_test"):
    # Every test empties every table; never point that at a real database.
    raise RuntimeError("CMS_TEST_DATABASE_URL must name a database ending in _test")

os.environ.update(
    {
        "DATA_DIR": str(_TEST_DATA_DIR),
        "DB_PATH": str(_TEST_DB_PATH),
        "DATABASE_URL": POSTGRES_TEST_URL if ON_POSTGRES else f"sqlite:///{_TEST_DB_PATH}",
        "ENV": "test",
        "ADMIN_SESSION_COOKIE_SECURE": "false",
        # Orion logs from tests stay out of the repository's logs folder.
        "CMS_RUNTIME_LOG_DIR": str(_TEST_ROOT / "logs" / "runtime"),
    }
)

from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.core import config  # noqa: E402
from app.db import SessionLocal, engine  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.migrate import head_revision, migrate_to_head  # noqa: E402
from app.main import app  # noqa: E402
from app.models import AdminUser, SiteMembership  # noqa: E402
from app.services.auth._passwords import make_password_hash  # noqa: E402
from app.services.sites.queries import get_default_site  # noqa: E402
from tests.support.helpers.sites import TwoSiteOwners, two_site_owners  # noqa: E402

if config.DATA_DIR != _TEST_DATA_DIR.resolve():
    raise RuntimeError(f"Refusing to run tests against DATA_DIR={config.DATA_DIR}")

TEST_ADMIN_USERNAME = "test-admin"
TEST_ADMIN_PASSWORD = "test-admin-password"


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    shutil.rmtree(_TEST_ROOT, ignore_errors=True)


def _rebuild_postgres_schema() -> None:
    engine.dispose()
    with engine.begin() as connection:
        connection.execute(text("drop schema public cascade"))
        connection.execute(text("create schema public"))
    migrate_to_head()


def _postgres_revision() -> str | None:
    with engine.connect() as connection:
        if not connection.execute(text("select to_regclass('alembic_version')")).scalar():
            return None
        return connection.execute(text("select version_num from alembic_version")).scalar()


_HEAD_REVISION = head_revision()


@pytest.fixture(scope="session")
def migrated_template() -> Path:
    """A database built by running every migration once, copied for each test.

    On Postgres the test database itself is rebuilt once and emptied per test.
    """
    _TEST_DATA_DIR.mkdir(parents=True, exist_ok=True)
    if ON_POSTGRES:
        _rebuild_postgres_schema()
        return _TEMPLATE_DB_PATH
    migrate_to_head()
    engine.dispose()
    shutil.copyfile(_TEST_DB_PATH, _TEMPLATE_DB_PATH)
    return _TEMPLATE_DB_PATH


@pytest.fixture
def fresh_db(migrated_template: Path) -> Iterator[None]:
    """Empty, fully migrated database and an empty media folder for one test."""
    if ON_POSTGRES:
        if _postgres_revision() != _HEAD_REVISION:
            # A migration test left the shared database at an older revision.
            _rebuild_postgres_schema()
        tables = ", ".join(f'"{table.name}"' for table in Base.metadata.sorted_tables)
        with engine.begin() as connection:
            connection.execute(text(f"truncate {tables} restart identity cascade"))
    else:
        engine.dispose()
        shutil.copyfile(migrated_template, _TEST_DB_PATH)
    shutil.rmtree(config.MEDIA_DIR, ignore_errors=True)
    config.MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    yield


@pytest.fixture
def db(fresh_db: None) -> Iterator[Session]:
    with SessionLocal() as session:
        yield session


@pytest.fixture
def client(fresh_db: None) -> TestClient:
    """Anonymous client for the app, with no server running."""
    return TestClient(app)


@pytest.fixture
def admin_client(client: TestClient, db: Session) -> TestClient:
    """Client logged in as a freshly seeded admin, owner of the default site."""
    user = AdminUser(
        username=TEST_ADMIN_USERNAME,
        # Low iteration count keeps logins fast; verify reads it from the hash.
        password_hash=make_password_hash(TEST_ADMIN_PASSWORD, iterations=1000),
        is_active=True,
    )
    db.add(user)
    db.flush()
    db.add(SiteMembership(site_id=get_default_site(db).id, admin_user_id=user.id, role="owner"))
    db.commit()

    res = client.post(
        "/api/admin/v1/auth/login",
        json={"username": TEST_ADMIN_USERNAME, "password": TEST_ADMIN_PASSWORD},
    )
    assert res.status_code == 200, res.text
    return client


@pytest.fixture
def operator_client(admin_client: TestClient, db: Session) -> TestClient:
    """The admin client, as a FaberMax platform operator: may also write slot section layouts."""
    user = db.query(AdminUser).filter(AdminUser.username == TEST_ADMIN_USERNAME).one()
    user.is_platform_operator = True
    db.commit()
    return admin_client


@pytest.fixture
def sites(db: Session) -> TwoSiteOwners:
    """Two sites, each with an owner client on its own address, for isolation tests."""
    return two_site_owners(db)
