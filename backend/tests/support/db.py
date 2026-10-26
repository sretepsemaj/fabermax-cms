from __future__ import annotations

import os

# Set CMS_TEST_DATABASE_URL to a Postgres database whose name ends in _test
# to run the suite against Postgres; otherwise it runs on a temporary SQLite
# file. See tests/conftest.py and `make test-postgres`.
POSTGRES_TEST_URL = (os.environ.get("CMS_TEST_DATABASE_URL") or "").strip()
ON_POSTGRES = POSTGRES_TEST_URL.startswith("postgresql")
