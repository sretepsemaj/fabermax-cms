from __future__ import annotations

import pytest
from sqlalchemy.orm import Session

from app.models import AdminUser
from tests.support.helpers.admin_auth import PASSWORD, USERNAME
from tests.support.payloads.admin_auth import seed_admin_user


@pytest.fixture
def user(db: Session) -> AdminUser:
    return seed_admin_user(db, username=USERNAME, password=PASSWORD)
