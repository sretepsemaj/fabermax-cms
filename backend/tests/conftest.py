from __future__ import annotations

import os
import shutil
import tempfile
from collections.abc import Iterator
from pathlib import Path

import pytest

# Point the app at a throwaway data directory before anything imports `app`.
# app.core.config resolves DATA_DIR and DATABASE_URL at import time, so this
# must run first or tests would write to backend/data/app.db.
_TEST_ROOT = Path(tempfile.mkdtemp(prefix="fabermax-cms-tests-"))
_TEST_DATA_DIR = _TEST_ROOT / "data"
_TEST_DB_PATH = _TEST_DATA_DIR / "test.db"
_TEMPLATE_DB_PATH = _TEST_ROOT / "migrated-template.db"

os.environ.update(
    {
        "DATA_DIR": str(_TEST_DATA_DIR),
        "DB_PATH": str(_TEST_DB_PATH),
        "DATABASE_URL": f"sqlite:///{_TEST_DB_PATH}",
        "ENV": "test",
        "ADMIN_SESSION_COOKIE_SECURE": "false",
    }
)

from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.core import config  # noqa: E402
from app.db import SessionLocal, engine  # noqa: E402
from app.db.migrate import migrate_to_head  # noqa: E402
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


@pytest.fixture(scope="session")
def migrated_template() -> Path:
    """A database built by running every migration once, copied for each test."""
    _TEST_DATA_DIR.mkdir(parents=True, exist_ok=True)
    migrate_to_head()
    engine.dispose()
    shutil.copyfile(_TEST_DB_PATH, _TEMPLATE_DB_PATH)
    return _TEMPLATE_DB_PATH


@pytest.fixture
def fresh_db(migrated_template: Path) -> Iterator[None]:
    """Empty, fully migrated database and an empty media folder for one test."""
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
def sites(db: Session) -> TwoSiteOwners:
    """Two sites, each with an owner client on its own address, for isolation tests."""
    return two_site_owners(db)
